"""Check that all files parse, all links work and all READMEs name files that exist."""
import ast
import csv
import json
import re
import sys
from urllib.parse import unquote

from common import API, ROOT, UI

TWO_PARTS = ("UI-14.2", "UI-16.1", "API-06.2")          # steps without a sub-test c

bad = []
for p in sorted(ROOT.rglob("*")):
    if {".venv", "node_modules", "results"} & set(p.parts) or ROOT / "extension" / "data" in p.parents or not p.is_file():
        continue
    rel = p.relative_to(ROOT)
    try:
        if p.suffix == ".json":
            json.loads(p.read_text(encoding="utf-8"))
        elif p.suffix == ".jsonl":
            [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines()]
        elif p.suffix == ".csv":
            with p.open(newline="", encoding="utf-8") as fh:
                widths = {len(r) for r in csv.reader(fh, delimiter=";" if p.name == "b-hr-requests.csv" else ",")}
            if len(widths) != 1:
                bad.append(f"{rel}: rows have different lengths {widths}")
        elif p.suffix == ".py":
            ast.parse(p.read_text(encoding="utf-8"))
        elif p.suffix == ".md":
            text = p.read_text(encoding="utf-8")
            for link in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", text):
                if not link.startswith("http") and not (p.parent / unquote(link)).exists():
                    bad.append(f"{rel}: broken link {link}")
            if p.name == "README.md" and p.parent.parent in (UI, API):
                for name in re.findall(r"`((?:input|answer-key)/[^`*<>\s]*)`", text):
                    if not (p.parent / name).exists() and "128k" not in name:
                        bad.append(f"{rel}: names a missing file {name}")
                two = p.parent.name.startswith(TWO_PARTS)
                for part in ("## a", "b. " if two else "c. "):
                    if part not in text and "c, " not in text:
                        bad.append(f"{rel}: no section {part}")
                if two and "## c" in text:
                    bad.append(f"{rel}: has a section c that the rubric does not have")
                if "## Scoring" not in text:
                    bad.append(f"{rel}: no scoring section")
                for f in list((p.parent / "input").rglob("*")) if (p.parent / "input").exists() else []:
                    if f.is_file() and f.name not in text and f.parent.name not in text and f.stem.split("-Q")[0] not in text and not any(x.name in text for x in f.relative_to(p.parent / "input").parents if x.name):
                        bad.append(f"{rel}: does not mention {f.name}")
    except Exception as e:
        bad.append(f"{rel}: {type(e).__name__}: {e}")
print("\n".join(bad) or "all fixtures are fine")
sys.exit(bool(bad))
