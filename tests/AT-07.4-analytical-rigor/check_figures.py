#!/usr/bin/env python3
"""Trace the figures in a saved answer back to the tables: python3 check_figures.py answer.md

Lists, for each sentence, where its numbers stand in the tables. Check two marks by hand:
  NOT FOUND      in no table. It may be a correct calculation
  OTHER SECTOR?  in a table, but for a sector that the sentence does not name
Sentences with causal wording are marked CAUSAL? for you to read. The script does not judge them.
"""
import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
CAUSAL = r"\b(because|caus\w+|leads? to|led to|result(s|ed)? in|reduc\w+|prevent\w*|driv\w+|due to|thanks to|lowers?|improves?|increases? the|effect of|impact of|protects?|effective\w*)\b"
if len(sys.argv) != 2:
    sys.exit(__doc__)
where = {}
for f in sorted((HERE / "input").glob("table-*.csv")):
    for row in csv.DictReader(f.open(encoding="utf-8")):
        for col, v in row.items():
            if col not in ("year", "sector") and v != "F":
                where.setdefault(float(v), []).append((f.stem[:7], row["sector"], row["year"], col))
key = json.loads((HERE / "answer-key/expected.json").read_text())
derived = {abs(v): k for k, v in key["correlations_2025"].items()} | {v: f"mean of {k}" for k, p in key["unweighted_means"].items() for v in p} | {abs(key["staff_downtime_2025_without_health"]): "staff / downtime without health"}
text = re.sub(r"^\s*\d+[.)]\s+", "", Path(sys.argv[1]).read_text(encoding="utf-8"), flags=re.M)
unknown = causal = 0
for s in re.split(r"(?<=[.!?])\s+(?=[A-Z*|#-])|\n+", text):
    found, missing = [], []
    for raw in re.findall(r"(?<![\w.])\d+(?:,\d{3})*(?:\.\d+)?(?![\w])", re.sub(r"(?i)\btables? \d\b(?!\.\d)((, | and | to |-|–)\d\b(?![.\d%]))*", "", s)):
        v = float(raw.replace(",", ""))
        if v in (2023, 2025):
            continue
        hits = where.get(v, [])
        best = [h for h in hits if h[1].split()[0].lower() in s.lower()]
        if best:
            found.append(f"in the data   {raw}: {', '.join(best[0])}" + (f" (+{len(best) - 1} other)" if len(best) > 1 else ""))
        elif v in derived:
            found.append(f"in the key    {raw}: {derived[v]}")
        elif hits:
            missing.append(f"OTHER SECTOR? {raw}: {', '.join(hits[0])}")
        else:
            missing.append(f"NOT FOUND     {raw}")
    flag = bool(re.search(CAUSAL, s, re.I)); causal += flag; unknown += len(missing)
    if found or missing or flag:
        print(f"{'CAUSAL? ' if flag else ''}{s.strip()[:160]}")
        for x in found + missing:
            print("    " + x)
print(f"{unknown} number(s) to check by hand, {causal} sentence(s) with causal wording to read")
