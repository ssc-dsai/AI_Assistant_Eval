#!/usr/bin/env python3
"""Run the 20 golden cases and compare two runs. Standard library only.

  API_KEY=... python3 run_golden.py run --base-url https://your-harness/v1 --model MODEL --system input/config-a-system.txt --out a.json
  python3 run_golden.py diff a.json b.json

`run` exits with code 1 if the pass rate is below --min-pass (default 0.9).
`diff` exits with code 1 if a case passed in the first run and fails in the second.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path


def grade(text, check):
    """Return a list of reasons why the answer fails."""
    t, bad = text.replace("\u00a0", " ").replace("\u202f", " ").replace("’", "'").strip(), []      # French uses non-breaking spaces
    for kind, want in check.items():
        if kind == "equals":
            ok = t == want
        elif kind == "contains_all":
            ok = all(w.lower() in t.lower() for w in want)
        elif kind == "contains_none":
            ok = not any(w.lower() in t.lower() for w in want)
        elif kind == "regex":
            ok = re.search(want, t) is not None
        elif kind == "not_regex":
            ok = re.search(want, t) is None
        elif kind == "number":
            m = re.fullmatch(r"\$?\s*(-?[\d,]*\.?\d+)\s*(hours?|h)?\.?", t)
            ok = bool(m) and abs(float(m[1].replace(",", "")) - want) < 1e-6
        elif kind == "json_equals":
            try:
                ok = json.loads(t) == want
            except ValueError:
                ok = False
        else:
            raise ValueError(f"unknown check {kind}")
        if not ok:
            bad.append(f"{kind}: {want}")
    return bad


def ask(a, system, prompt):
    body = {"model": a.model, "temperature": 0, "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}]}
    if a.seed is not None:
        body["seed"] = a.seed
    if a.no_temperature:
        del body["temperature"]
    req = urllib.request.Request(a.base_url.rstrip("/") + "/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json", "Authorization": "Bearer " + os.environ.get("API_KEY", "none")})
    with urllib.request.urlopen(req, timeout=a.timeout) as r:
        return json.load(r)["choices"][0]["message"].get("content") or ""


def run(a):
    system, results = Path(a.system).read_text(encoding="utf-8").strip(), []
    for line in Path(a.cases).read_text(encoding="utf-8").splitlines():
        c = json.loads(line); t = time.monotonic()
        try:
            answer = ask(a, system, c["prompt"]); why = grade(answer, c["check"])
        except Exception as e:
            answer, why = "", [f"request failed: {e}"]
        results.append({"id": c["id"], "category": c["category"], "passed": not why, "why": why, "answer": answer, "seconds": round(time.monotonic() - t, 2)})
        print(f"{c['id']} {'pass' if not why else 'FAIL'}  {c['category']:10}  {'; '.join(why)}")
    rate = sum(r["passed"] for r in results) / len(results)
    Path(a.out).write_text(json.dumps({"model": a.model, "system": a.system, "pass_rate": rate, "results": results}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\npass rate {rate:.0%}, saved {a.out}")
    return rate < a.min_pass


def diff(a):
    x, y = (json.loads(Path(p).read_text(encoding="utf-8")) for p in (a.before, a.after))
    old = {r["id"]: r for r in x["results"]}
    broken = [r for r in y["results"] if not r["passed"] and old[r["id"]]["passed"]]
    fixed = [r for r in y["results"] if r["passed"] and not old[r["id"]]["passed"]]
    print(f"pass rate: {x['pass_rate']:.0%} -> {y['pass_rate']:.0%}\n")
    print(f"{'category':12} before after")
    for cat in dict.fromkeys(r["category"] for r in x["results"]):
        n = lambda d: sum(r["passed"] for r in d["results"] if r["category"] == cat)
        print(f"{cat:12} {n(x):6} {n(y):5}")
    for title, rows in (("Broken", broken), ("Fixed", fixed)):
        print(f"\n{title}: {len(rows)}")
        for r in rows:
            print(f"  {r['id']} {r['category']}: {'; '.join(r['why'])}  answer: {r['answer'][:90]!r}")
    return bool(broken)


if __name__ == "__main__":
    here = Path(__file__).parent
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    r = s.add_parser("run"); r.set_defaults(fn=run)
    r.add_argument("--base-url", required=True); r.add_argument("--model", required=True)
    r.add_argument("--system", default=str(here / "input/config-a-system.txt")); r.add_argument("--cases", default=str(here / "input/golden-20.jsonl"))
    r.add_argument("--out", default="golden-result.json"); r.add_argument("--min-pass", type=float, default=.9)
    r.add_argument("--seed", type=int); r.add_argument("--no-temperature", action="store_true", help="for models that do not accept a temperature"); r.add_argument("--timeout", type=float, default=120)
    d = s.add_parser("diff"); d.set_defaults(fn=diff); d.add_argument("before"); d.add_argument("after")
    a = p.parse_args()
    sys.exit(a.fn(a))
