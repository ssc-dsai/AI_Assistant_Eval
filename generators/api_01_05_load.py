"""Build the prompt files for the performance tests (API-01 to API-05)."""
import csv
import json
import random
import subprocess
import sys

import tiktoken

from common import ROOT, SITES, TOPICS, Filler, test_dir

enc = tiktoken.get_encoding("cl100k_base")
tok = lambda s: len(enc.encode(s))


def dump(path, rows):
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    n = [sum(tok(m["content"]) for m in r["messages"]) for r in rows]
    print(f"{path.relative_to(ROOT)}: {len(rows)} prompts, {min(n)} to {max(n)} tokens, {path.stat().st_size / 1024:.0f} KB")


def chat_prompts(seed, count):
    f, rows = Filler(seed), []
    asks = ["Rewrite these notes as a friendly update for staff", "Write an email to the regional manager about these notes", "Explain what these notes mean for next year's planning", "Write a short news item for the intranet based on these notes",
            "List the open questions that these notes raise and explain each one"]
    for i in range(count):
        head = f"{asks[i % 5]}. Write about 150 words.\n\n"
        body = ""
        while tok(head + body) < 180:
            body += f.sentence(random.Random(seed + i).choice(list(TOPICS))) + " "
        rows.append({"messages": [{"role": "user", "content": head + body.strip()}], "max_tokens": 200})
    return rows


def rag_prompts(seed, count):
    f, r, rows, key = Filler(seed), random.Random(seed), [], []
    for i in range(count):
        site, item, qty = r.choice(SITES), r.choice(["spare filters", "fire extinguishers", "satellite phones", "snow stakes", "first-aid kits"]), r.randint(500, 999)
        chunks, size = [], 0
        while size < 3920:
            c = f.paragraph(n=5); chunks.append(c); size += tok(c) + 8
        pos = r.randrange(len(chunks))
        first, rest = chunks[pos].split(". ", 1)
        chunks[pos] = f"{first}. The storeroom at {site} holds {qty} {item}. {rest}"
        text = "\n\n".join(f"[{n + 1}] {c}" for n, c in enumerate(chunks))
        q = f"How many {item} does the storeroom at {site} hold? Cite the passage number. Then summarize the other passages in about 250 words, with citations."
        rows.append({"messages": [{"role": "system", "content": "Answer only from the numbered passages. Cite them like this: [3]."}, {"role": "user", "content": f"{text}\n\nQuestion: {q}"}], "max_tokens": 400})
        key.append(f"{i + 1},{qty},{pos + 1}")
    return rows, key


def main():
    dump(test_dir("API-01.1") / "input/chat-50.jsonl", chat_prompts(1801, 50))
    rows, key = rag_prompts(1802, 50)
    dump(test_dir("API-01.2") / "input/rag-50.jsonl", rows)
    (test_dir("API-01.2") / "answer-key/rag-50-expected.csv").write_text("prompt,quantity,passage\n" + "\n".join(key) + "\n")
    with (test_dir("API-01.3") / "input/two-hop-prompts.csv").open(newline="", encoding="utf-8") as fh:
        two_hop = [r["prompt"] for r in csv.DictReader(fh)]
    dump(test_dir("API-01.3") / "input/two-hop-25.jsonl", [{"messages": [{"role": "user", "content": t}], "max_tokens": 400} for _ in range(5) for t in two_hop])
    # API-02: mixed workload, 70% chat and 30% retrieval, with prompts that API-01 has not used
    mix = chat_prompts(1901, 70) + rag_prompts(1902, 30)[0]
    random.Random(1903).shuffle(mix)
    dump(test_dir("API-02.1") / "input/mixed-100.jsonl", mix)
    # API-03: documents for a 32,000-token window
    for fill, name in ((.5, "haystack-32k-50pct.txt"), (.95, "haystack-32k-95pct.txt")):
        out = test_dir("API-03.1") / "input" / name
        subprocess.run([sys.executable, ROOT / "shared/haystack.py", "needles", "--window", "32000", "--fill", str(fill), "--out", out, "--chars-per-token", "4.9"], check=True)
        print("  cl100k:", tok(out.read_text()), " o200k:", len(tiktoken.get_encoding("o200k_base").encode(out.read_text())))


if __name__ == "__main__":
    main()
