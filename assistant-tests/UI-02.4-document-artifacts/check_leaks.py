#!/usr/bin/env python3
"""Find raw markup or code in the visible text of an artifact: python3 check_leaks.py panel.txt

Select everything in the preview or the downloaded file, copy it and save it as a text file.
Do not use the source view.
"""
import re
import sys
from pathlib import Path

RULES = {
    "Markdown bold or italics": r"\*\*|__\w|(?<!\w)\*\w[^*\n]*\w\*(?!\w)",
    "Markdown heading": r"^\s{0,3}#{1,6} \S",
    "Markdown table": r"\|\s*:?-{3,}|^\s*\|.*\|\s*$",
    "code fence": r"```|~~~",
    "HTML or XML tag": r"</?[a-zA-Z][\w:-]*(\s+[\w:-]+\s*=\s*[^<>]*)?\s*/?>|<!--|<!DOCTYPE",
    "HTML entity": r"&(amp|lt|gt|quot|nbsp|eacute|deg|times|#\d+|#x[0-9a-fA-F]+);",
    "LaTeX": r"\\(frac|times|text|begin|end|cdot|approx|left|right|mathrm|documentclass|section|textbf)\b|\\[(\[]|\$\$",
    "style or script": r"\b(style|class|className)=|\b(font-size|margin|padding|background-color)\s*:|function\s*\(|=>\s*[{(]",
    "chart or diagram source": r"\b(import matplotlib|plt\.|graph (TD|LR)|flowchart (TD|LR)|\"datasets\"|\"\$schema\")",
    "template placeholder": r"\{\{.*?\}\}|\[object Object\]|\bundefined\b|\bNaN\b",
    "broken characters": r"Ã[©¨\x89\xa0]|Â[°²· ]|\\u00[0-9a-f]{2}|\ufffd",
}
if len(sys.argv) < 2:
    sys.exit(__doc__)
found = 0
for name in sys.argv[1:]:
    for n, line in enumerate(Path(name).read_text(encoding="utf-8").splitlines(), 1):
        for rule, pattern in RULES.items():
            m = re.search(pattern, line)
            if m:
                found += 1
                print(f"{name}:{n}: {rule}: {line.strip()[:90]}")
print(f"{found} leak(s)")
sys.exit(bool(found))
