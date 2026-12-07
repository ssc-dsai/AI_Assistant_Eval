#!/usr/bin/env python3
"""Show how many input tokens an OpenAI-compatible endpoint reports for the files in token-counts.csv.

  API_KEY=... python3 token_meter.py --base-url URL/v1 --model M

The tokens that the endpoint adds to every message are measured first, with a
one-word message, and subtracted. Fill your_tokenizer in the CSV file to get
the difference in percent.
"""
import argparse
import csv
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "shared"))
from loadgen import stream_once  # noqa: E402

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--base-url", required=True); p.add_argument("--model", required=True)
p.add_argument("--counts", default=str(Path(__file__).resolve().parent / "input/token-counts.csv"))
a = p.parse_args()


def reported(text):
    r = stream_once(a.base_url, a.model, {"messages": [{"role": "user", "content": text}], "max_tokens": 5}, 600)
    if not r["input_tokens"]:                              # a thinking model may return no text, which is fine here
        sys.exit(f"the endpoint reported no input tokens (status {r['status']})")
    return r["input_tokens"]


extra = reported("Hello") - 1
print(f"added to every message: about {extra} tokens\n")
with open(a.counts, newline="", encoding="utf-8-sig") as fh:
    for row in csv.DictReader(fh):
        n = reported((ROOT / row["file"]).read_text(encoding="utf-8")) - extra
        own = row["your_tokenizer"].strip()
        print(f"{row['file']}: reported {n}, " + (f"your tokenizer {own}, difference {100 * (n / float(own) - 1):+.1f}%" if own else f"cl100k {row['cl100k_tokens']}, o200k {row['o200k_tokens']}"))
