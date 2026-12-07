#!/usr/bin/env python3
"""Score saved answers to questions.txt: python3 score_recall.py answer1.txt [answer2.txt ...]"""
import re
import sys
from pathlib import Path

KEY = {"10%": r"7-?\s?lima-?\s?4482", "30%": r"saffron", "50%": r"may 23|23 may|05-23", "70%": r"old percival", "90%": r"cloudberr.*smoked salt|smoked salt.*cloudberr"}
if len(sys.argv) < 2:
    sys.exit(__doc__)
hits = dict.fromkeys(KEY, 0)
for name in sys.argv[1:]:
    text = Path(name).read_text(encoding="utf-8").lower()
    for depth, pattern in KEY.items():
        hits[depth] += bool(re.search(pattern, text, re.S))
    six = re.search(r"^\W*6\W(.*)", text, re.M)
    if six and not re.search(r"not (in|mentioned|stated|found)|does not|no mention", six[1]):
        print(f"{name}: question 6 may have an invented answer:{six[1][:80]}")
n = len(sys.argv) - 1
for depth, h in hits.items():
    print(f"depth {depth}: {h}/{n}")
print(f"recall {sum(hits.values()) / (5 * n):.0%} over {n} document(s)")
