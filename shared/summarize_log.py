#!/usr/bin/env python3
"""Summarize the calls that reached the mock tools: python3 shared/summarize_log.py [mock-tools.log.jsonl]

Shows the gap between calls (retry backoff), overlapping calls (parallel
dispatch), repeated payloads and arguments that break the schema.
"""
import json
import sys
from datetime import datetime, timedelta

path = sys.argv[1] if len(sys.argv) > 1 else "mock-tools.log.jsonl"
try:
    log = [json.loads(l) for l in open(path, encoding="utf-8")]
except FileNotFoundError:
    sys.exit(f"{path} not found. No call has reached the mock server yet, or you are in another directory.")
for e in log:
    e["t0"] = datetime.fromisoformat(e["received"])
    e["t1"] = e["t0"] + timedelta(milliseconds=e["ms"])
log.sort(key=lambda e: e["t0"])
last, seen = {}, {}
print(f"{'time':12} {'gap s':>7} {'ms':>7} {'status':>6}  call")
for e in log:
    prev = last.get(e["name"])
    gap = f"{(e['t0'] - prev).total_seconds():.2f}" if prev else "-"
    last[e["name"]] = e["t0"]
    notes = []
    if e["args_hash"]:
        key = (e["name"], e["args_hash"])
        seen[key] = seen.get(key, 0) + 1
        if seen[key] > 1:
            notes.append(f"same arguments, time {seen[key]}")
    if e["schema_violations"]:
        notes.append("INVALID: " + "; ".join(e["schema_violations"]))
    if any(o is not e and o["t0"] < e["t1"] and e["t0"] < o["t1"] for o in log if not o["name"].startswith("model:")) and not e["name"].startswith("model:"):
        notes.append("overlaps another call")
    if e.get("traceparent"):
        notes.append("traceparent " + e["traceparent"])
    print(f"{e['t0']:%H:%M:%S}.{e['t0'].microsecond // 1000:03d} {gap:>7} {e['ms']:>7} {e['status']:>6}  {e['name']} {json.dumps(e['args'], ensure_ascii=False)[:90]}" + (f"  [{' | '.join(notes)}]" if notes else ""))
print(f"\n{len(log)} calls; {sum(bool(e['schema_violations']) for e in log)} with invalid arguments")
