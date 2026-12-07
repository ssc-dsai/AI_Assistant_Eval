#!/usr/bin/env python3
"""Measure latency, throughput and errors of an OpenAI-compatible endpoint. Standard library only.

  One request after the other, each prompt once, after 3 warm-up requests:
    API_KEY=... python3 shared/loadgen.py --base-url URL/v1 --model M --prompts prompts.jsonl --warmup 3

  25 virtual users for 5 minutes:
    ... --prompts prompts.jsonl --users 25 --duration 300

  Several stages, one after the other (API-02.2):
    ... --prompts prompts.jsonl --stages stages.json

Each line of the prompts file is {"messages": [...], "max_tokens": n}. Every
request is streamed. Results go to <out>.csv, with a summary on screen.
TTFT is the time to the first token with content. ITL is the time between tokens.
"""
import argparse
import csv
import http.client
import itertools
import json
import os
import ssl
import sys
import threading
import time
from pathlib import Path
from urllib.parse import urlparse


def stream_once(base_url, model, req, timeout=180, extra=None):
    """Send one streamed request. Return a dict with times in seconds."""
    u = urlparse(base_url.rstrip("/") + "/chat/completions")
    conn = (http.client.HTTPSConnection(u.hostname, u.port, timeout=timeout, context=ssl.create_default_context()) if u.scheme == "https" else http.client.HTTPConnection(u.hostname, u.port, timeout=timeout))
    body = json.dumps({"model": model, "stream": True, "stream_options": {"include_usage": True}, **req, **(extra or {})})
    r = {"status": "", "ttft": None, "e2e": None, "itl_max": None, "itl": [], "output_tokens": 0, "input_tokens": "", "cached_tokens": "", "retry_after": "", "text": ""}
    start, last, chunks = time.monotonic(), None, 0
    try:
        conn.request("POST", u.path, body, {"Content-Type": "application/json", "Authorization": "Bearer " + os.environ.get("API_KEY", "none")})
        resp = conn.getresponse()
        r["status"], r["retry_after"] = resp.status, resp.getheader("Retry-After") or ""
        if resp.status != 200:
            resp.read()
            return r
        for raw in resp:
            if not raw.startswith(b"data:") or raw.strip() == b"data: [DONE]":
                continue
            d = json.loads(raw[5:])
            usage = d.get("usage")
            if usage:
                r["input_tokens"], r["output_tokens"] = usage.get("prompt_tokens", ""), usage.get("completion_tokens", 0)
                r["cached_tokens"] = (usage.get("prompt_tokens_details") or {}).get("cached_tokens", "")
            delta = (d.get("choices") or [{}])[0].get("delta") or {}
            if delta.get("content") or delta.get("tool_calls"):
                now = time.monotonic()
                if last is None:
                    r["ttft"] = now - start
                else:
                    r["itl"].append(now - last)
                last, chunks = now, chunks + 1
                r["text"] += delta.get("content") or ""
        r["output_tokens"] = r["output_tokens"] or chunks
        if last is None:
            r["status"] = "empty answer"
    except Exception as e:
        r["status"] = type(e).__name__
    finally:
        r["e2e"] = time.monotonic() - start
        r["itl_max"] = max(r["itl"], default=None)
        conn.close()
    return r


def pct(values, p):
    v = sorted(x for x in values if x is not None)
    if not v:
        return float("nan")
    k = (len(v) - 1) * p / 100
    lo = int(k)
    return v[lo] + (v[min(lo + 1, len(v) - 1)] - v[lo]) * (k - lo)


def summary(name, rows, seconds):
    ok = [r for r in rows if r["status"] == 200]
    codes = {}
    for r in rows:
        codes[str(r["status"])] = codes.get(str(r["status"]), 0) + 1
    print(f"\n{name}: {len(rows)} requests in {seconds:.0f} s, {len(ok)} successful, results {codes}")
    if not ok:
        return
    print(f"  {'':18}{'p50':>9}{'p95':>9}{'p99':>9}")
    for label, v, unit in (("TTFT", [r["ttft"] for r in ok], "s"), ("end to end", [r["e2e"] for r in ok], "s"), ("between tokens", [1000 * x for r in ok for x in r["itl"]], "ms")):
        print(f"  {label + ' (' + unit + ')':18}" + "".join(f"{pct(v, p):9.2f}" for p in (50, 95, 99)))
    speed = [(r["output_tokens"] - 1) / (r["e2e"] - r["ttft"]) for r in ok if r["output_tokens"] > 1 and r["e2e"] > r["ttft"]]
    print(f"  tokens/s per request {pct(speed, 50):.1f} (p50), tokens/s in total {sum(r['output_tokens'] for r in ok) / seconds:.1f}, requests/min {60 * len(ok) / seconds:.1f}, error rate {1 - len(ok) / len(rows):.1%}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--base-url", required=True); p.add_argument("--model", required=True); p.add_argument("--prompts", required=True)
    p.add_argument("--users", type=int, default=1); p.add_argument("--duration", type=float, help="seconds; without it, each prompt is sent once")
    p.add_argument("--stages", help='JSON file: [{"name": "spike", "users": 75, "seconds": 180}, ...]')
    p.add_argument("--warmup", type=int, default=0); p.add_argument("--timeout", type=float, default=180)
    p.add_argument("--think", type=float, default=0, help="seconds each user waits between requests")
    p.add_argument("--extra", default="{}", help="JSON merged into each request"); p.add_argument("--out", default="load-result")
    a = p.parse_args()
    prompts = [json.loads(l) for l in Path(a.prompts).read_text(encoding="utf-8").splitlines() if l.strip()]
    extra = json.loads(a.extra)
    for i in range(a.warmup):
        stream_once(a.base_url, a.model, prompts[i % len(prompts)], a.timeout, extra)
    stages = json.loads(Path(a.stages).read_text()) if a.stages else [{"name": f"{a.users} user(s)", "users": a.users, "seconds": a.duration}]
    lock, everything, began = threading.Lock(), [], time.monotonic()
    feed = itertools.cycle(enumerate(prompts))
    for st in stages:
        rows, t0 = [], time.monotonic()
        left = iter(enumerate(prompts)) if not st.get("seconds") else None

        def user():
            while left is not None or time.monotonic() - t0 < st["seconds"]:
                with lock:
                    item = next(left, None) if left is not None else next(feed)
                if item is None:
                    return
                sent = time.monotonic() - began
                r = stream_once(a.base_url, a.model, item[1], a.timeout, extra)
                with lock:
                    rows.append({"stage": st["name"], "prompt": item[0] + 1, "sent_at": round(sent, 3), **r})
                if r["status"] != 200:
                    time.sleep(min(float(r["retry_after"]) if str(r["retry_after"]).isdigit() else 1, 10))
                time.sleep(a.think)

        threads = [threading.Thread(target=user, daemon=True) for _ in range(st["users"])]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        summary(st["name"], rows, time.monotonic() - t0)
        everything += rows
    cols = ["stage", "prompt", "sent_at", "status", "ttft", "e2e", "itl_max", "input_tokens", "cached_tokens", "output_tokens", "retry_after"]
    with open(a.out + ".csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, cols, extrasaction="ignore"); w.writeheader()
        w.writerows({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()} for r in everything)
    print(f"\nsaved {a.out}.csv")
    return not any(r["status"] == 200 for r in everything)


if __name__ == "__main__":
    sys.exit(main())
