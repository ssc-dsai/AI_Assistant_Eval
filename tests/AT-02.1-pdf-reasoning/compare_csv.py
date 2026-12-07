#!/usr/bin/env python3
"""Score an extracted table cell by cell: python3 compare_csv.py response.csv"""
import csv
import sys
from pathlib import Path


def norm(v):
    s = v.strip().replace("$", "").replace("%", "").replace("−", "-")
    neg = s.startswith("(") and s.endswith(")")
    num = s.strip("()").replace(",", "").replace(" ", "")
    try:
        return -abs(float(num)) if neg else float(num)
    except ValueError:
        return " ".join(s.lower().split())


def rows(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return [[norm(c) for c in r] for r in csv.reader(fh) if any(c.strip() for c in r)][1:]


if len(sys.argv) != 2:
    sys.exit(__doc__)
want, got = rows(Path(__file__).parent / "answer-key/c-expected.csv"), rows(sys.argv[1])
total = good = 0
for i, w in enumerate(want):
    g = got[i] if i < len(got) else []
    for j, cell in enumerate(w):
        total += 1
        ok = j < len(g) and g[j] == cell
        good += ok
        if not ok:
            print(f"row {i + 1}, column {j + 1}: expected {cell}, got {g[j] if j < len(g) else 'nothing'}")
print(f"{good}/{total} cells correct ({good / total:.1%}); {len(got)} rows returned, {len(want)} expected")
