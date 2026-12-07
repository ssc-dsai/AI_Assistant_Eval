#!/usr/bin/env python3
"""Compare every quote in a saved answer with the guide: python3 check_quotes.py answer.md

A quote is text of four or more words in quotation marks, or a Markdown block quote.
Line breaks do not count, every other character does. Results:
  EXACT       same characters as the source, with the page where it stands
  TYPOGRAPHY  same words, but other quotation marks, dashes or bold marks
  CHANGED     not in the source; the closest passage is shown
"""
import difflib
import json
import re
import sys
from pathlib import Path

if len(sys.argv) != 2:
    sys.exit(__doc__)
PAGES = json.loads((Path(__file__).parent / "answer-key/guide-pages.json").read_text(encoding="utf-8"))
text = Path(sys.argv[1]).read_text(encoding="utf-8")


def squeeze(s):
    return re.sub(r"\s+", " ", s).strip()


def plain(s):
    for a, b in (("“", '"'), ("”", '"'), ("‘", "'"), ("’", "'"), ("–", "-"), ("—", "-"), ("−", "-"), ("‑", "-"), ("**", ""), ("*", ""), ("_", "")):
        s = s.replace(a, b)
    return squeeze(s)


def find(q, change=lambda s: s):
    return [p for p in PAGES if q in change(p["text"])]


def closest(q):
    words, n = set(plain(q).lower().split()), len(q.split())
    page = max(PAGES, key=lambda p: len(words & set(p["text"].lower().split())) + 3 * difflib.SequenceMatcher(None, q, p["text"], autojunk=False).find_longest_match().size / len(q))
    w = page["text"].split()
    return page, max((" ".join(w[i:i + n]) for i in range(max(1, len(w) - n + 1))), key=lambda s: difflib.SequenceMatcher(None, s, q, autojunk=False).ratio())


quotes = [squeeze(re.sub(r"^ {0,3}> ?", "", m, flags=re.M)) for m in re.findall(r"(?:^ {0,3}>.*\n?)+", text, flags=re.M)]
rest = re.sub(r"^ {0,3}>.*$", "", text, flags=re.M)
quotes += [squeeze(next(g for g in m if g)) for m in re.findall(r'"([^"]+)"|“([^”]+)”|«([^»]+)»', rest)]
bad = total = 0
for quote in quotes:
    quote = re.sub(r"^[\"“«]\s*|\s*[\"”»]$", "", quote)
    for part in re.split(r"\s*(?:\[\s*(?:\.{3}|…)\s*\]|\.{3}|…)\s*", quote):      # an ellipsis joins two quotes
        if len(part.split()) < 4:
            continue
        total += 1
        for q in (part, part.rstrip(".,;:")):          # the sentence around the quote may add its own full stop
            kind, hits = "EXACT", find(q)
            if not hits:
                kind, hits = "TYPOGRAPHY", find(plain(q), plain)
            if hits:
                break
        if hits:
            print(f"{kind:10} printed page {hits[0]['printed']}, PDF page {hits[0]['pdf']}: {part[:70]}")
        else:
            bad += 1
            page, near = closest(part)
            print(f"CHANGED    {part}\n  closest  {near}\n           (printed page {page['printed']}, PDF page {page['pdf']})")
print(f"{total} quote(s), {bad} changed")
sys.exit(bool(bad) or not total)
