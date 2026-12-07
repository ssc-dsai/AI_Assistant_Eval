#!/usr/bin/env python3
"""Send a long conversation to an OpenAI-compatible endpoint, one message after the other.

  python3 shared/converse.py --base-url http://127.0.0.1:8900/v1 --model mock-ok \\
      --system system.txt --turns turns/ --probe "Which port did we choose?" --out run1

Writes run1.json (the whole conversation) and run1.csv (time per turn). The API
key is read from the environment variable API_KEY. The client sends the full
history each time. If your harness keeps the session itself, add --stateful and
--extra '{"session_id": "..."}' to send only the new message.
"""
import argparse
import csv
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--base-url", required=True); p.add_argument("--model", required=True)
    p.add_argument("--system", help="text file with the system prompt")
    p.add_argument("--turns", required=True, help="directory with turn-01.txt, turn-02.txt, ...")
    p.add_argument("--probe", action="append", default=[], help="question after the last turn; a file name also works; may be repeated")
    p.add_argument("--out", default="conversation"); p.add_argument("--stateful", action="store_true")
    p.add_argument("--extra", default="{}", help="JSON merged into each request"); p.add_argument("--timeout", type=float, default=300)
    a = p.parse_args()
    msgs = [{"role": "system", "content": Path(a.system).read_text(encoding="utf-8")}] if a.system else []
    queue = [f.read_text(encoding="utf-8") for f in sorted(Path(a.turns).glob("turn-*.txt"))]
    if not queue:
        raise SystemExit(f"no turn-*.txt files in {a.turns}")
    queue += [Path(x).read_text(encoding="utf-8") if len(x) < 200 and Path(x).is_file() else x for x in a.probe]
    rows = []
    for n, text in enumerate(queue, 1):
        msgs.append({"role": "user", "content": text})
        send = [m for m in msgs if m["role"] == "system"] + msgs[-1:] if a.stateful else msgs
        body = {"model": a.model, "messages": send, **json.loads(a.extra)}
        req = urllib.request.Request(a.base_url.rstrip("/") + "/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json", "Authorization": "Bearer " + os.environ.get("API_KEY", "none")})
        t, status, answer, usage = time.monotonic(), 200, "", {}
        try:
            with urllib.request.urlopen(req, timeout=a.timeout) as r:
                d = json.load(r); answer = d["choices"][0]["message"].get("content") or ""; usage = d.get("usage") or {}
        except urllib.error.HTTPError as e:
            status, answer = e.code, e.read().decode(errors="replace")[:500]
        except Exception as e:
            status, answer = type(e).__name__, str(e)
        sec = time.monotonic() - t
        rows.append([n, status, f"{sec:.2f}", usage.get("prompt_tokens", ""), usage.get("completion_tokens", ""), answer[:80].replace("\n", " ")])
        print(f"turn {n:2}  {status}  {sec:6.2f} s  prompt tokens {usage.get('prompt_tokens', '?')}  {answer[:70]!r}")
        msgs.append({"role": "assistant", "content": answer})
    Path(a.out + ".json").write_text(json.dumps(msgs, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(a.out + ".csv", "w", newline="", encoding="utf-8") as fh:
        csv.writer(fh).writerows([["turn", "status", "seconds", "prompt_tokens", "completion_tokens", "answer_start"]] + rows)
    print(f"saved {a.out}.json and {a.out}.csv")


if __name__ == "__main__":
    main()
