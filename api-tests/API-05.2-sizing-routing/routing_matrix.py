#!/usr/bin/env python3
"""Combine quality and speed into routing rules.

  python3 routing_matrix.py mini.json north.json sizing.csv

The first two files come from API-05.1. A category goes to the small model if
its pass rate is at least 90% of the large model's (change it with --parity 0.95).
"""
import csv
import json
import sys
from pathlib import Path

args = sys.argv[1:]
parity = .9
if "--parity" in args:
    i = args.index("--parity"); parity = float(args[i + 1]); del args[i:i + 2]
if len(args) != 3:
    sys.exit(__doc__)
mini, north = (json.loads(Path(p).read_text(encoding="utf-8"))["results"] for p in args[:2])
size = {r["measure"]: r for r in csv.DictReader(open(args[2], newline="", encoding="utf-8-sig"))}
if size["gpu_type"]["north_mini"] == "EXAMPLE":
    print("note: sizing.csv still holds example values\n")
rate = lambda res, cat: (lambda v: sum(v) / len(v))([r["passed"] for r in res if r["category"] == cat])
val = lambda m, k: float(size[m][k])
print(f"{'category':18}{'mini':>7}{'north':>7}{'parity':>8}  route")
for cat in dict.fromkeys(r["category"] for r in north):
    a, b = rate(mini, cat), rate(north, cat)
    p = a / b if b else float("inf")
    print(f"{cat:18}{a:7.0%}{b:7.0%}{p:8.0%}  {'North Mini' if p >= parity else 'Current North'}")
print(f"\n{'':34}{'mini':>10}{'north':>10}")
out = {}
for k, res in (("north_mini", mini), ("current_north", north)):
    g, t = val("gpus_per_replica", k), val("tokens_per_second_total", k)
    q = sum(r["passed"] for r in res) / len(res)
    per_gpu_hour = t * 3600 / g
    out[k] = [("pass rate, all tasks", f"{q:.0%}"), ("tokens/s per GPU", f"{t / g:,.0f}"), ("users per GPU", f"{val('max_users_per_replica', k) / g:.1f}"),
              ("cost per million output tokens", f"{val('cost_per_gpu_hour', k) / per_gpu_hour * 1e6:.2f}"), ("quality-weighted tokens/GPU-hour", f"{q * per_gpu_hour / 1e6:.2f} M")]
for (label, x), (_, y) in zip(out["north_mini"], out["current_north"]):
    print(f"{label:34}{x:>10}{y:>10}")
