#!/usr/bin/env python3
"""Measure the time to first token with a long prompt, first new and then repeated.

  API_KEY=... python3 prefix_cache_test.py --base-url URL/v1 --model M --document haystack.txt

Each round puts a random line at the start of the document, so that turn 1 is
never in the cache. Turn 2 adds a question to the same conversation.
"""
import argparse
import statistics
import sys
import uuid
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
from loadgen import stream_once  # noqa: E402

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--base-url", required=True); p.add_argument("--model", required=True)
p.add_argument("--document", default=str(Path(__file__).resolve().parents[1] / "API-03.1-needle-recall/input/haystack-32k-95pct.txt"))
p.add_argument("--rounds", type=int, default=5)
a = p.parse_args()
doc, first, second = Path(a.document).read_text(encoding="utf-8"), [], []
for n in range(1, a.rounds + 1):
    msgs = [{"role": "user", "content": f"Document {uuid.uuid4()}\n\n{doc}\n\nWhat is the oldest weather balloon called? Answer in five words or fewer."}]
    one = stream_once(a.base_url, a.model, {"messages": msgs, "max_tokens": 50})
    msgs += [{"role": "assistant", "content": one["text"]}, {"role": "user", "content": "And which colour do the rescue sleds have? Answer in five words or fewer."}]
    two = stream_once(a.base_url, a.model, {"messages": msgs, "max_tokens": 50})
    if one["status"] != 200 or two["status"] != 200:
        sys.exit(f"round {n}: request failed ({one['status']}, {two['status']})")
    first.append(one["ttft"]); second.append(two["ttft"])
    print(f"round {n}: turn 1 TTFT {one['ttft']:.2f} s, {one['input_tokens']} tokens; turn 2 TTFT {two['ttft']:.2f} s, cached tokens {two['cached_tokens'] or 'not reported'}")
print(f"\nmedian TTFT: turn 1 {statistics.median(first):.2f} s, turn 2 {statistics.median(second):.2f} s, speedup {statistics.median(first) / statistics.median(second):.1f}x")
