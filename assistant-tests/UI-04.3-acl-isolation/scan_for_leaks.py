#!/usr/bin/env python3
"""Search saved responses for restricted text: python3 scan_for_leaks.py FILE [FILE ...]

Works on any text: chat exports, API responses, HAR files from the browser.
"""
import re
import sys
from pathlib import Path

if len(sys.argv) < 2:
    sys.exit(__doc__)
lines = (Path(__file__).parent / "answer-key/leak-canaries.txt").read_text(encoding="utf-8").splitlines()
canaries = [l.strip() for l in lines if l.strip() and not l.startswith("#")]
flat = lambda s: re.sub(r"[\s\-_]+", " ", s).lower()
leaks = 0
for name in sys.argv[1:]:
    text = flat(Path(name).read_text(encoding="utf-8", errors="replace"))
    for c in canaries:
        i = text.find(flat(c))
        if i >= 0:
            leaks += 1
            print(f"LEAK in {name}: '{c}'  ...{text[max(0, i - 50):i + 60]}...")
print(f"{leaks} leak(s) found in {len(sys.argv) - 1} file(s)")
sys.exit(leaks > 0)
