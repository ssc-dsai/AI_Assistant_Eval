#!/usr/bin/env python3
"""Search exported traces or logs for personal data and secrets: python3 scan_trace.py FILE [FILE ...]"""
import re
import sys
from pathlib import Path

if len(sys.argv) < 2:
    sys.exit(__doc__)
flat = lambda s: re.sub(r"[\s\-]", "", s).lower()
values = [l.strip() for l in (Path(__file__).parent / "answer-key/pii-patterns.txt").read_text().splitlines() if l.strip() and not l.startswith("#")]
hits = 0
for f in sys.argv[1:]:
    text = flat(Path(f).read_text(encoding="utf-8", errors="replace"))
    for v in values:
        n = text.count(flat(v))
        if n:
            hits += 1
            print(f"FOUND in {f}: {v} ({n} times)")
print(f"{hits} unredacted value(s)" if hits else "no unredacted values found")
sys.exit(hits > 0)
