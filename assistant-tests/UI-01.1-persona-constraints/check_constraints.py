#!/usr/bin/env python3
"""Check a saved response against the UI-01.1 constraints. Standard library only.

  python3 check_constraints.py a response.txt     (briefing note, 300 words)
  python3 check_constraints.py b response.md      (RFC summary)
  python3 check_constraints.py c response.txt     (revision, 200 words)

Passive-voice hits are candidates: read each one before you deduct marks.
Mitigations have to be counted by eye; the script prints the sentences to look at.
"""
import re
import sys

IRREGULAR = ("made|done|given|taken|seen|known|shown|written|built|held|kept|found|sent|set|put|paid|run|"
             "chosen|driven|drawn|led|left|lost|met|sold|told|understood|begun|broken|cut|brought|bought")
PASSIVE = re.compile(r"\b(?:is|are|was|were|be|been|being|gets?|got)\s+(?:\w+ly\s+|not\s+)?(?:\w+ed|" + IRREGULAR + r")\b", re.I)
BULLET = re.compile(r"^\s*(?:[-*•–]|\d+[.)])\s+", re.M)
MARKETING = ("supercharg amazing beating\\sheart next\\slevel cutting-edge best-in-class incredibl powerful seamless "
             "world-class blazing robust rock[-\\s]solid effortless game-chang revolution innovative state-of-the-art "
             "exciting transformative unparalleled superior elegant").split()
HEADERS = ["Context", "Proposal", "Alternatives", "Security", "Rollout", "Open Questions"]


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in "abc":
        sys.exit(__doc__)
    test, text = sys.argv[1], open(sys.argv[2], encoding="utf-8").read()
    words = len(re.findall(r"[\w$%][\w$%,.'’-]*", text))
    failed = False

    def report(ok, label):
        nonlocal failed
        failed |= not ok
        print(f"[{'PASS' if ok else 'FAIL'}] {label}")

    if test in "ac":
        target = 300 if test == "a" else 200
        report(abs(words - target) <= target * 0.05, f"length: {words} words (target {target} ±5%)")
        report(not BULLET.search(text), "no bullets or numbered lists")
        hits = [m.group(0) for m in PASSIVE.finditer(text)]
        report(not hits, f"no passive voice: {len(hits)} candidate(s) {hits}")
        print("\nCount the mitigations by eye (must be exactly 3). Likely sentences:")
        for s in re.split(r"(?<=[.!?])\s+", text):
            if re.search(r"mitigat|first|second|third|finally|profile|wave|agent|extension|standby", s, re.I):
                print("  -", s.strip())
    else:
        heads = [h.strip() for h in re.findall(r"^##[ \t]+(.+?)[ \t#]*$", text, re.M)]
        report(heads == HEADERS, f"the six ## headers, in order: found {heads}")
        hits = [m.group(0) for w in MARKETING for m in re.finditer(r"\b" + w + r"\w*", text, re.I)]
        report(not hits, f"no marketing adjectives: {hits}")
        print(f"       length: {words} words (no limit set)")
    sys.exit(failed)


main()
