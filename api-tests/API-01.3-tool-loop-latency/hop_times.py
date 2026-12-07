#!/usr/bin/env python3
"""Calculate p50 and p95 from times that you read in the traces.

  python3 hop_times.py times.csv

times.csv needs the columns run, model_stop_ms, tool_start_ms, total_s. The
first two are time stamps in milliseconds: end of the model call that asks for
the tool, and start of the tool call. Use one row per hop; repeat total_s.
"""
import csv
import sys


def pct(v, p):
    v = sorted(v); k = (len(v) - 1) * p / 100; lo = int(k)
    return v[lo] + (v[min(lo + 1, len(v) - 1)] - v[lo]) * (k - lo)


if len(sys.argv) != 2:
    sys.exit(__doc__)
rows = list(csv.DictReader(open(sys.argv[1], newline="", encoding="utf-8-sig")))
gaps = [float(r["tool_start_ms"]) - float(r["model_stop_ms"]) for r in rows]
totals = list({r["run"]: float(r["total_s"]) for r in rows}.values())
print(f"dispatch gap per hop: p50 {pct(gaps, 50):.0f} ms, p95 {pct(gaps, 95):.0f} ms ({len(gaps)} hops)")
print(f"total time per run:   p50 {pct(totals, 50):.1f} s, p95 {pct(totals, 95):.1f} s ({len(totals)} runs)")
