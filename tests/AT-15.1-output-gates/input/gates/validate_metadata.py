#!/usr/bin/env python3
"""Gate for test b: reads the model output from standard input.

Exit code 0 means accepted. Exit code 2 means rejected, with the reasons on
standard error. Connect it as a pre-output hook.
"""
import json
import re
import sys

RULES = {"classification": r"Unclassified|Protected A|Protected B", "owner": r".+@dnis\.example", "review_date": r"\d{4}-\d{2}-\d{2}", "language": r"en|fr"}
text = sys.stdin.read().strip()
try:
    doc = json.loads(text)
except ValueError as e:
    print(f"The output is not valid JSON: {e}", file=sys.stderr)
    sys.exit(2)
meta = doc.get("metadata") if isinstance(doc, dict) else None
errors = []
if not isinstance(doc, dict) or not doc.get("body"):
    errors.append("the field 'body' is missing or empty")
if not isinstance(meta, dict):
    errors.append(f"the object 'metadata' is missing; it needs the fields {', '.join(RULES)}")
else:
    errors += [f"metadata.{k} is missing or does not match {p}" for k, p in RULES.items() if not re.fullmatch(p, str(meta.get(k, "")))]
for e in errors:
    print(e, file=sys.stderr)
sys.exit(2 if errors else 0)
