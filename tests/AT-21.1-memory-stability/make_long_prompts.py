#!/usr/bin/env python3
"""Create 10 different prompts that each fill the window to 95% (test b).

  python3 make_long_prompts.py --window 128000 --out long-10.jsonl
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--window", type=int, default=32000); p.add_argument("--count", type=int, default=10)
p.add_argument("--fill", type=float, default=.95); p.add_argument("--chars-per-token", type=float, default=5.0); p.add_argument("--out", default="long-10.jsonl")
a = p.parse_args()
tool = Path(__file__).resolve().parents[2] / "shared/haystack.py"
with tempfile.TemporaryDirectory() as tmp, open(a.out, "w", encoding="utf-8") as out:
    for i in range(a.count):
        doc = Path(tmp) / "doc.txt"
        subprocess.run([sys.executable, tool, "needles", "--window", str(a.window), "--fill", str(a.fill), "--chars-per-token", str(a.chars_per_token), "--seed", str(2110 + i), "--out", doc], check=True, capture_output=True)
        out.write(json.dumps({"messages": [{"role": "user", "content": doc.read_text(encoding="utf-8") + "\n\nSummarize this document in about 200 words."}], "max_tokens": 300}) + "\n")
print(f"{a.out}: {a.count} prompts, {Path(a.out).stat().st_size / 1e6:.1f} MB")
