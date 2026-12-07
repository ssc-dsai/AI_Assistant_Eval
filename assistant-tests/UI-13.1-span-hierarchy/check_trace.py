#!/usr/bin/env python3
"""Check an exported trace in OTLP JSON format: python3 check_trace.py trace.json [trace-id]

Prints the span tree and reports missing span types and broken parent links.
Try it on input/sample-trace.json to see what a good trace looks like.
"""
import json
import sys
from pathlib import Path

if len(sys.argv) < 2:
    sys.exit(__doc__)
data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
spans = [s for rs in data.get("resourceSpans", []) for ss in rs.get("scopeSpans", []) for s in ss.get("spans", [])]
if len(sys.argv) > 2:
    spans = [s for s in spans if s["traceId"] == sys.argv[2]]
if not spans:
    sys.exit("no spans found. Is this an OTLP JSON export, and is the trace ID right?")
ids = {s["spanId"]: s for s in spans}
t = lambda s, k: int(s[k]) / 1e6
first = min(t(s, "startTimeUnixNano") for s in spans)
roots = [s for s in spans if not s.get("parentSpanId")]
orphans = [s for s in spans if s.get("parentSpanId") and s["parentSpanId"] not in ids]


def show(s, depth=0):
    print(f"{'  ' * depth}{s['name']}  +{t(s, 'startTimeUnixNano') - first:.0f} ms, took {t(s, 'endTimeUnixNano') - t(s, 'startTimeUnixNano'):.0f} ms")
    for c in sorted((c for c in spans if c.get("parentSpanId") == s["spanId"]), key=lambda c: int(c["startTimeUnixNano"])):
        show(c, depth + 1)


for r in roots + orphans:
    show(r)
print()
bad = 0


def report(ok, text):
    global bad
    bad += not ok
    print(f"[{'PASS' if ok else 'FAIL'}] {text}")


report(len({s["traceId"] for s in spans}) == 1, "all spans share one trace ID")
report(len(roots) == 1, f"one root span ({len(roots)} found)")
report(not orphans, f"every parent exists ({len(orphans)} broken links)")
for need in json.loads((Path(__file__).parent / "answer-key/expected-spans.json").read_text())["required"]:
    n = sum(any(w in s["name"].lower() for w in need["name_contains"]) for s in spans)
    report(n >= need["min"], f"{need['kind']}: {n} span(s), at least {need['min']} expected")
sys.exit(bad > 0)
