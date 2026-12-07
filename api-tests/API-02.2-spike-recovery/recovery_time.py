#!/usr/bin/env python3
"""Find out how long recovery takes after a spike: python3 recovery_time.py api-02-2.csv

Compares the p95 total time in 30-second blocks after the spike with the p95
before it. Recovered = the first of two blocks in a row at no more than 120%.
"""
import csv
import sys


def p95(v):
    v = sorted(v); k = (len(v) - 1) * .95; lo = int(k)
    return v[lo] + (v[min(lo + 1, len(v) - 1)] - v[lo]) * (k - lo)


if len(sys.argv) != 2:
    sys.exit(__doc__)
rows = list(csv.DictReader(open(sys.argv[1], newline="")))
stages = list(dict.fromkeys(r["stage"] for r in rows))
if len(stages) != 3:
    sys.exit(f"expected 3 stages, found {stages}")
ok = [r for r in rows if r["status"] == "200"]
base = p95([float(r["e2e"]) for r in ok if r["stage"] == stages[0]])
after = [(float(r["sent_at"]), float(r["e2e"])) for r in ok if r["stage"] == stages[2]]
t0 = min(float(r["sent_at"]) for r in rows if r["stage"] == stages[2])
print(f"p95 before the spike: {base:.2f} s")
blocks = {}
for t, e in after:
    blocks.setdefault(int((t - t0) // 30), []).append(e)
good = {}
for b in sorted(blocks):
    v = p95(blocks[b]); good[b] = v <= 1.2 * base
    print(f"  {b * 30:4} to {b * 30 + 30:4} s: p95 {v:6.2f} s  {'back to normal' if good[b] else ''}")
done = next((b for b in sorted(good) if good[b] and good.get(b + 1, True)), None)
print("not recovered within the measured time" if done is None else f"recovered after about {done * 30} s")
bad = {}
for r in rows:
    if r["status"] != "200":
        key = r["status"] + (" with Retry-After" if r["retry_after"] else " without Retry-After" if r["status"] == "429" else "")
        bad[key] = bad.get(key, 0) + 1
print("rejected or failed requests:", bad or "none")
