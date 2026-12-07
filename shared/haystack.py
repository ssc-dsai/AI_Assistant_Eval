#!/usr/bin/env python3
"""Build long test inputs of a chosen size. Standard library only.

  Document with five hidden facts (API-03.1), for a 128,000-token window at 95%:
    python3 shared/haystack.py needles --window 128000 --fill 0.95 --out haystack.txt

  Twenty chat messages that overflow a window (UI-09.1), for 128,000 tokens at 110%:
    python3 shared/haystack.py turns --window 128000 --fill 1.10 --out turns/

Sizes are estimates. Tokenizers differ, so count the result with the tokenizer
of the model under test and correct with --chars-per-token (default 5.0, which
is measured on this text with the cl100k tokenizer).
"""
import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from filler import Filler  # noqa: E402

RESERVE = 600      # tokens left free for the question and the answer

NEEDLES = {        # depth: sentence. The questions and answers are in API-03.1
    0.1: "The access code for the Tuktoyaktuk seed vault is 7-Lima-4482.",
    0.2: "The research vessel Arctic Sandpiper carries exactly 14 ice buoys on each trip.",
    0.3: "Marguerite Okpik chose the colour saffron for the new rescue sleds.",
    0.5: "The lighthouse at Cape Merrow is switched off every year on May 23.",
    0.7: "The oldest weather balloon in the collection is called Old Percival.",
    0.8: "Each ice buoy carried by the Arctic Sandpiper weighs 35 kilograms.",
    0.9: "The winning recipe at the Baker Lake fair used cloudberries and smoked salt.",
}


def needles(a):
    chars = int((a.window * a.fill - RESERVE * (a.fill > .9)) * a.chars_per_token)
    f, paras, size = Filler(a.seed), [], 0
    while size < chars:
        p = f.paragraph(); paras.append(p); size += len(p) + 2
    out, pos, todo = [], 0, sorted(NEEDLES.items())
    placed = []
    for p in paras:
        while todo and pos >= todo[0][0] * size:
            d, s = todo.pop(0)
            first, rest = p.split(". ", 1)
            p = f"{first}. {s} {rest}"
            placed.append((d, round(pos / size, 3)))
        out.append(p); pos += len(p) + 2
    text = "\n\n".join(out)
    Path(a.out).write_text(text, encoding="utf-8")
    print(f"{a.out}: {len(text):,} characters, about {len(text) / a.chars_per_token:,.0f} tokens, {len(placed)} facts at {[d for d, _ in placed]}")


def turns(a):
    script = json.loads(Path(a.script).read_text(encoding="utf-8")) if a.script else {}
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    per_turn = int(a.window * a.fill / a.turns * a.chars_per_token)
    f, total = Filler(a.seed), 0
    for n in range(1, a.turns + 1):
        head = script.get(str(n), "")
        intro = (head + "\n\n" if head else "") + f"Background reading, part {n} of {a.turns}. Reply only with: Noted.\n\n"
        body = ""
        while len(intro) + len(body) < per_turn:
            body += f.paragraph() + "\n\n"
        text = (intro + body).rstrip() + "\n"
        (out / f"turn-{n:02d}.txt").write_text(text, encoding="utf-8"); total += len(text)
    print(f"{out}: {a.turns} messages, {total:,} characters, about {total / a.chars_per_token:,.0f} tokens")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="mode", required=True)
    for name, fn, fill in (("needles", needles, .95), ("turns", turns, 1.1)):
        s = sub.add_parser(name)
        s.add_argument("--window", type=int, required=True, help="context window in tokens")
        s.add_argument("--fill", type=float, default=fill, help="share of the window to fill, for example 0.5")
        s.add_argument("--out", required=True)
        s.add_argument("--chars-per-token", type=float, default=5.0)
        s.add_argument("--seed", type=int, default=2001)
        if name == "turns":
            s.add_argument("--turns", type=int, default=20)
            s.add_argument("--script", help='JSON file {"2": "text to put at the start of message 2"}')
        s.set_defaults(fn=fn)
    args = p.parse_args()
    args.fn(args)
