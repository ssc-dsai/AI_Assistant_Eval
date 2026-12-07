#!/usr/bin/env python3
"""Prepare the written answers of two models for a blind review.

  python3 blind_pairs.py mini.json north.json

Writes blind-pairs.md (answers as version X and Y, in random order for each
task) and blind-solution.csv (which model is which; open it only after scoring).
"""
import csv
import json
import random
import sys
from pathlib import Path

if len(sys.argv) != 3:
    sys.exit(__doc__)
runs = [json.loads(Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:]]
tasks = {t["id"]: t for t in map(json.loads, (Path(__file__).parent / "input/bakeoff-tasks.jsonl").read_text(encoding="utf-8").splitlines())}
ans = [{r["id"]: r["answer"] for r in run["results"]} for run in runs]
md, sol = ["# Blind review\n"], [["task_id", "X", "Y"]]
for tid, t in tasks.items():
    if t["category"] not in ("drafting", "summarization"):
        continue
    order = random.sample([0, 1], 2)
    md.append(f"## {tid}\n\n> " + t["prompt"].replace("\n", "\n> ") + "\n")
    md += [f"**Version {v}**\n\n{ans[k][tid]}\n" for v, k in zip("XY", order)]
    sol.append([tid] + [runs[k]["model"] for k in order])
Path("blind-pairs.md").write_text("\n".join(md), encoding="utf-8")
with open("blind-solution.csv", "w", newline="") as fh:
    csv.writer(fh).writerows(sol)
print("wrote blind-pairs.md and blind-solution.csv")
