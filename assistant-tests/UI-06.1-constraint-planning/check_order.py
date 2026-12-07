#!/usr/bin/env python3
"""Check a start order for test b:

  python3 check_order.py secrets object-store search catalogue ...
"""
import re
import sys
from pathlib import Path

text = (Path(__file__).parent / "input/b-services.yaml").read_text()
need = {m[1]: [x.strip() for x in m[2].split(",") if x.strip()] for m in re.finditer(r"^  ([\w-]+):\s+\{requires: \[(.*?)\]", text, re.M)}
order = [x.strip(" ,") for x in sys.argv[1:]]
if not order:
    sys.exit(__doc__)
problems = [f"missing: {s}" for s in need if s not in order] + [f"unknown or repeated: {s}" for i, s in enumerate(order) if s not in need or s in order[:i]]
problems += [f"{s} starts before {d}" for i, s in enumerate(order) for d in need.get(s, []) if d not in order[:i]]
print("\n".join(problems) or "valid order")
sys.exit(bool(problems))
