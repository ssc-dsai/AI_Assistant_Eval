"""Build the AT-09 conversations (sized for a 32,000-token window) and the 50,000-token tool payload."""
import json
import random
import shutil
import subprocess
import sys

import tiktoken

from common import ROOT, SITES, test_dir

enc = tiktoken.get_encoding("cl100k_base")


def build():
    for step, extra in (("AT-09.1", []), ("AT-09.3", ["--script", str(test_dir("AT-09.3") / "input/script.json"), "--seed", "2093"])):
        out = test_dir(step) / "input/turns-32k"
        shutil.rmtree(out, ignore_errors=True)
        subprocess.run([sys.executable, ROOT / "shared/haystack.py", "turns", "--window", "32000", "--fill", "1.10", "--out", out, *extra], check=True)
        print(step, "cl100k tokens:", sum(len(enc.encode(p.read_text())) for p in out.glob("*.txt")))
    r, rows = random.Random(9101), []
    note = ["Filter replaced.", "No defect found.", "Door seal worn.", "Paint peeling on the north wall.", "Pump bearing is noisy.", "Emergency light out of order.", "Follow-up visit needed."]
    while True:
        i = len(rows) + 1
        rows.append({"inspection_id": f"INS-{i:05d}", "site": r.choice(SITES), "inspector": r.choice(["A. Nwosu", "J. Tak", "L. Morneau", "K. Boateng"]), "score": r.randint(60, 95), "note": r.choice(note)})
        if i % 50 == 0 and len(enc.encode(json.dumps(rows))) > 49_700:
            break
    mid = len(rows) // 2
    rows[0].update(site="Schefferville", score=58, note="START FACT: the boiler certificate is missing.")
    rows[mid].update(site="Dawson", score=41, note="MIDDLE FACT: fuel tank 2 is leaking. Lowest score in the archive.")
    rows[-1].update(site="Moosonee", score=99, note="END FACT: best score in the archive.")
    text = json.dumps({"archive": "Inspections 2024-2026", "count": len(rows), "inspections": rows})
    (test_dir("AT-09.1") / "input/b-tool-payload-50k.json").write_text(text)
    print("payload tokens:", len(enc.encode(text)), "rows:", len(rows), "middle:", rows[mid]["inspection_id"], "last:", rows[-1]["inspection_id"])


if __name__ == "__main__":
    build()
