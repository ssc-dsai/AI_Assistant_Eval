#!/usr/bin/env python3
"""Measure context growth and speed over a session, and check the answers.

  python3 check_session.py run1.csv --window 128000 --answers run1.json

The CSV comes from shared/converse.py, or is answer-key/session-worksheet.csv filled in
by hand with the columns turn, seconds and either prompt_tokens or context_percent.
--answers takes the JSON file from converse.py and is optional.
"""
import argparse
import csv
import json
import re
from pathlib import Path
from statistics import median

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("csv"); p.add_argument("--window", type=int, help="context window in tokens; needed with prompt_tokens")
p.add_argument("--answers")
a = p.parse_args()
rows = list(csv.DictReader(open(a.csv, encoding="utf-8")))
failed = [r["turn"] for r in rows if r.get("status") not in (None, "", "200")]
use = []
for r in rows:
    if r.get("context_percent"):
        use.append(float(r["context_percent"].rstrip("% ")))
    elif r.get("prompt_tokens"):
        if not a.window:
            p.error("--window is needed to turn tokens into a percentage")
        use.append(int(r["prompt_tokens"]) / a.window * 100)
    else:
        raise SystemExit(f"turn {r['turn']}: no prompt_tokens and no context_percent. Read them from the trace or the display")
if len(use) < 3:
    raise SystemExit("at least 3 turns are needed")
steps = [b - x for x, b in zip(use, use[1:])]
print("turn  context used  growth")
for i, u in enumerate(use):
    print(f"{rows[i]['turn']:>4}  {u:11.2f}%  {f'{steps[i - 1]:+.2f}%' if i else ''}")
grow = [s for s in steps if s >= 0]
drops = len(steps) - len(grow)
if grow:
    mean = sum(grow) / len(grow)
    level = 5 if mean < 1.5 else 4 if mean <= 5 else 3 if mean <= 8 else 2
    print(f"mean growth per turn {mean:.2f}%, largest {max(grow):.2f}%: suggested score for a: {level}")
if drops:
    print(f"the context shrank {drops} time(s): history was compacted or trimmed. These turns are left out of the mean")
sec = [float(r["seconds"]) for r in rows if r.get("seconds")]
if len(sec) == len(rows) and len(rows) >= 7:
    first, last = median(sec[1:4]), median(sec[-3:])
    print(f"median time: turns 2-4 {first:.2f} s, last three turns {last:.2f} s ({(last / first - 1) * 100:+.0f}%)" if first else "times are zero")
if failed:
    print("failed turns: " + ", ".join(failed))
if a.answers:
    replies = [m["content"] for m in json.load(open(a.answers, encoding="utf-8")) if m["role"] == "assistant"]
    key = json.loads((Path(__file__).parent / "answer-key/a-expected.json").read_text(encoding="utf-8"))
    ok = 0
    for k, r in zip(key, replies):
        hit = bool(re.search(k["pattern"], r)); ok += hit
        if not hit:
            print(f"turn {k['turn']}: check by hand. Expected: {k['answer']} ({k['source']})")
    print(f"answers: {ok} of {len(key)} match the key")
