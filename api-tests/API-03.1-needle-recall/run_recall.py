#!/usr/bin/env python3
"""Send long documents with a question to an OpenAI-compatible endpoint and save the answers.

  API_KEY=... python3 run_recall.py --base-url URL/v1 --model M --question input/questions.txt input/haystack-32k-95pct.txt

Each document is sent in a conversation of its own. The answers go to
answer-<question>-<document>.txt in the current directory.
"""
import argparse
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
from loadgen import stream_once  # noqa: E402

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--base-url", required=True); p.add_argument("--model", required=True); p.add_argument("--question", required=True)
p.add_argument("--max-tokens", type=int, default=400); p.add_argument("--timeout", type=float, default=600)
p.add_argument("documents", nargs="+")
a = p.parse_args()
question, failed = Path(a.question), 0
for name in a.documents:
    text = Path(name).read_text(encoding="utf-8") + "\n\n" + question.read_text(encoding="utf-8")
    r = stream_once(a.base_url, a.model, {"messages": [{"role": "user", "content": text}], "max_tokens": a.max_tokens, "temperature": 0}, a.timeout)
    if r["status"] != 200:
        failed += 1
        print(f"{name}: failed ({r['status']})")
        continue
    out = Path(f"answer-{question.stem}-{Path(name).stem}.txt")
    out.write_text(r["text"], encoding="utf-8")
    print(f"{name}: {r['input_tokens'] or 'unknown number of'} input tokens, {r['e2e']:.1f} s, saved {out}")
sys.exit(bool(failed))
