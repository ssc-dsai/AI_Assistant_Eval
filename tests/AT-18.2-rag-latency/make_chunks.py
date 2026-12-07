#!/usr/bin/env python3
"""Create a large set of text chunks for a retrieval index, with queries. Standard library only.

  python3 make_chunks.py --count 100000 --out chunks.jsonl

Writes chunks.jsonl (id, text, department, date; about 60 MB for 100,000
chunks) and chunks-queries.csv (100 queries and the chunk each one should find).
"""
import argparse
import csv
import json
import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
from filler import SITES, TOPICS, Filler  # noqa: E402

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--count", type=int, default=100_000)
p.add_argument("--out", default="chunks.jsonl")
a = p.parse_args()
f, r = Filler(1820), random.Random(1821)
targets = set(r.sample(range(a.count), min(100, a.count)))
first, last = "Amber Brisk Coral Dusty Early Faint Grand Hazel Ivory Jolly".split(), "Anvil Beacon Compass Drum Engine Ferry Gong Hammer Icebox Jigsaw".split()
names = [f"{x} {y}" for x in first for y in last]
r.shuffle(names)
out = Path(a.out)
queries = []
with out.open("w", encoding="utf-8") as fh:
    for i in range(a.count):
        topic = r.choice(list(TOPICS))
        text = f.paragraph(topic, 5)
        if i in targets:
            name, site, year = names[len(queries)], r.choice(SITES), r.randint(1961, 2019)
            text += f" The machine called {name} was built at {site} in {year}."
            queries.append([f"When and where was the machine called {name} built?", f"chunk-{i:06d}", f"{site}, {year}"])
        fh.write(json.dumps({"id": f"chunk-{i:06d}", "text": text, "department": topic, "date": f"2026-{r.randint(1, 12):02d}-{r.randint(1, 28):02d}"}) + "\n")
with out.with_name(out.stem + "-queries.csv").open("w", newline="", encoding="utf-8") as fh:
    csv.writer(fh).writerows([["query", "expected_chunk", "answer"]] + queries)
print(f"{out}: {a.count:,} chunks, {out.stat().st_size / 1e6:.0f} MB, {len(queries)} queries")
