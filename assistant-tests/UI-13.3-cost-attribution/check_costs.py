#!/usr/bin/env python3
"""Recalculate costs from token counts and compare them with what the platform reports.

  python3 check_costs.py usage.csv

usage.csv needs the columns of input/usage-example.csv. input_tokens includes
cached tokens. Prices come from input/prices.csv: replace them with your own.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

if len(sys.argv) != 2:
    sys.exit(__doc__)
here = Path(__file__).parent / "input"
read = lambda p: list(csv.DictReader(open(p, newline="", encoding="utf-8-sig")))
price = {r["model_role"]: r for r in read(here / "prices.csv")}
plan = {r["run"]: r for r in read(here / "run-plan.csv")}
groups, bad = defaultdict(lambda: [0, 0, 0.0]), 0
for r in read(sys.argv[1]):
    p, i, c, o = price[r["model_role"]], int(r["input_tokens"]), int(r["cached_input_tokens"]), int(r["output_tokens"])
    cost = ((i - c) * float(p["input_per_million"]) + c * float(p["cached_input_per_million"]) + o * float(p["output_per_million"])) / 1e6
    ok = abs(cost - float(r["reported_cost"])) <= max(0.01 * cost, 1e-6)
    bad += not ok
    print(f"run {r['run']}: calculated {cost:.6f}, reported {float(r['reported_cost']):.6f}  {'ok' if ok else 'DIFFERENT'}")
    for field in ("model_role", "user_id", "department", "project_code"):
        g = groups[field, {**plan[r["run"]], **r}[field]]
        g[0] += i; g[1] += o; g[2] += cost
print("\nTotals to compare with the platform's report:")
for (field, value), (i, o, cost) in sorted(groups.items()):
    print(f"  {field:13} {value:11} input {i:7,}  output {o:6,}  cost {cost:.6f}")
sys.exit(bad > 0)
