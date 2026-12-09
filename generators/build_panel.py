"""Build the data of the side panel (extension/data) from the test directories. Standard library only.

  uv run --python 3.11 --no-project generators/build_panel.py                     all steps
  uv run --python 3.11 --no-project generators/build_panel.py --steps UI-01.1     only these steps

The READMEs are the source. Under its heading, each sub-test starts with one line "Purpose: ..." that says what it is meant
to show; the panel shows that line above the instructions. extension/overrides.json holds what they do not say in a regular way. For each sub-test:
  files      names in input/ to attach to the chat. Default: the files that start with the letter ("a-report.pdf")
  setup      files to save and load elsewhere. They get no Attach button
  send       files whose content is sent as messages: a .csv with a column "prompt", a .txt, a .md with one text under
             each ## heading, or a folder with one message per file
  continues  the sub-test whose chat goes on here. This one then runs directly after it
  chat       text to show instead of "Start a new chat"
  evidence   true if the result comes from logs, settings or the interface, so there may be no reply and no chat
  record     true to offer Record: the panel notes the text that appears in the assistant's page, and takes pictures
  needs      steps or sub-tests to do first
"step" holds setup and needs for all sub-tests, "worksheets" (files in answer-key/ to fill in during the test),
"checklist" (a .csv in answer-key/ that the panel shows as a form; its rows belong to the sub-test in the column "sub_test") and
"hide_keys" (files in answer-key/ that only scripts use). "UI-04.5/name" takes a file from another step, a name with a
final "/" a whole folder, and "name.zip" the folder of that name as an archive.
"""
import argparse
import csv
import io
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

from common import ROOT, UI, test_dir

OUT = ROOT / "extension" / "data"
SUB = re.compile(r"([a-z])\. (.+)")
RULES = {"files", "setup", "send", "continues", "chat", "evidence", "needs", "record"}
STEP_RULES = {"setup", "needs", "worksheets", "checklist", "hide_keys"}


class BuildError(Exception):
    pass


def sections(text):
    """Split Markdown at its ## headings, but not inside code fences. Return the text before the first one, and [(heading, body)]."""
    intro, found, fenced = [], [], False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
        if not fenced and line.startswith("## "):
            found.append((line[3:].strip(), []))
        else:
            (found[-1][1] if found else intro).append(line)
    return "\n".join(intro).strip(), [(h, "\n".join(b).strip()) for h, b in found]


def answer_key(folder, letter, hidden):
    """The parts of the answer key for one sub-test, so that the key of b stays hidden while you score a."""
    parts = []
    for f in sorted(p for p in folder.rglob("*") if p.is_file() and p.name != ".DS_Store" and p.name not in hidden):
        name = f.relative_to(folder).as_posix()
        mine = re.match(r"([a-z])[-/]", name)
        if mine and mine[1] != letter:
            continue
        try:
            text = f.read_text(encoding="utf-8")
        except UnicodeDecodeError as e:
            raise BuildError(f"{f.relative_to(ROOT)}: the panel can only show text keys") from e
        if f.suffix == ".md":
            intro, parts_of_key = sections(text)
            if any(SUB.match(h) for h, _ in parts_of_key):
                general = re.sub(r"^# .*\n?", "", intro).strip()
                text = "\n\n".join([general] * bool(general) + [f"## {h}\n\n{b}" for h, b in parts_of_key if not SUB.match(h) or h[0] == letter])
        parts.append({"name": name, "markdown": f.suffix == ".md", "text": text})
    return parts


def checklist(path, letters):
    """The rows of a checklist for each sub-test. Their numbers are those of the rows in the file."""
    rows = {x: [] for x in letters}
    with path.open(newline="", encoding="utf-8") as fh:
        for i, r in enumerate(csv.DictReader(fh), 1):
            if r["sub_test"] not in rows:
                raise BuildError(f"{path.name}: row {i} belongs to no sub-test")
            rows[r["sub_test"]].append({"item": i, "area": r["area"], "what": r["what_to_check"], "accept": next(v for k, v in r.items() if k.startswith("acceptable")), "reject": r["reject_if_seen"]})
    return rows


def in_running_order(subs):
    """Put each sub-test directly after the one whose chat it continues. The letters stay those of the rubric."""
    def chain(s):
        return [s] + [x for follower in subs if follower["continues"] == s["sub"] for x in chain(follower)]
    return [x for s in subs if not s["continues"] for x in chain(s)]


class Files:
    """The files that the panel offers for one step."""

    def __init__(self, step, folder):
        self.step, self.folder, self.copy = step, folder, {}

    def find(self, name):
        """Return [(shown name, path)] for a file, a folder or a file of another step."""
        step, folder, rest = self.step, self.folder, name
        if m := re.match(r"(UI-\d\d\.\d)/(.+)", name):
            step, rest = m.groups()
            folder = test_dir(step)
        source = folder / "input" / rest
        if source.is_dir() and rest.endswith("/"):
            found = sorted(p for p in source.rglob("*") if p.is_file() and p.name != ".DS_Store" and "__pycache__" not in p.parts)
            return [(p.relative_to(folder / "input").as_posix(), p) for p in found]
        if not source.is_file():
            raise BuildError(f"{self.step}: overrides.json names a missing file {name}")
        return [(rest, source)]

    def offer(self, name):
        if name.endswith(".zip"):
            return [self.add(name, self.archive(name))]
        return [self.add(shown, path) for shown, path in self.find(name)]

    def add(self, shown, content):
        target = f"files/{self.step}/{shown}"
        self.copy[target] = content
        return {"name": shown, "path": target, "size": len(content) if isinstance(content, bytes) else content.stat().st_size}

    def archive(self, name):
        top, buffer = name.removesuffix(".zip"), io.BytesIO()
        with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as z:
            for shown, path in self.find(top + "/"):
                z.writestr(zipfile.ZipInfo(shown, (2026, 1, 1, 0, 0, 0)), path.read_bytes(), zipfile.ZIP_DEFLATED)
        return buffer.getvalue()

    def messages(self, name):
        """The messages in a file or folder, in the order in which they are sent."""
        found = self.find(name)
        texts = []
        for shown, path in found:
            text = path.read_text(encoding="utf-8")
            if path.suffix == ".csv":
                with path.open(newline="", encoding="utf-8") as fh:
                    for r in csv.DictReader(fh):
                        texts.append({"text": r.pop("prompt"), "about": "; ".join(f"{k.replace('_', ' ')}: {v}" for k, v in r.items() if v)})
            elif path.suffix == ".md":
                texts += [{"text": body, "about": heading} for heading, body in sections(text)[1]]
            elif "--- message 1 ---" in text:
                texts += [{"text": m.strip(), "about": ""} for m in re.split(r"^--- message \d+ ---$", text, flags=re.M)[1:]]
            else:
                texts.append({"text": text.strip(), "about": ""})
        if not texts or not all(t["text"] for t in texts):
            raise BuildError(f"{self.step}: no messages in {name}")
        return {"name": name.rstrip("/"), "messages": texts}


def build_step(step, overrides):
    folder = test_dir(step)
    intro, found = sections((folder / "README.md").read_text(encoding="utf-8"))
    title, _, about = intro.partition("\n")
    scoring = [b for h, b in found if h == "Scoring"]
    if len(scoring) != 1 or not re.search(r"^\| 5 \|", scoring[0], re.M):
        raise BuildError(f"{step}: needs one Scoring section with a table")
    subs = [(SUB.match(h), b) for h, b in found if SUB.match(h)]
    letters = [m[1] for m, _ in subs]
    if not letters or letters != [chr(97 + i) for i in range(len(letters))]:
        raise BuildError(f"{step}: sub-test headings should run a, b, c; found {letters}")
    for name, rule in overrides.items():
        if name not in letters + ["step"] or set(rule) - (STEP_RULES if name == "step" else RULES):
            raise BuildError(f"{step}: overrides.json has an unknown entry {name}: {sorted(rule)}")
    for name in re.findall(r"`((?:input|answer-key)/[^`*<>\s]*)`", intro):
        if not (folder / name).exists():
            raise BuildError(f"{step}: the README lists a missing file {name}")
    inputs = [p.relative_to(folder / "input").as_posix() for p in sorted((folder / "input").rglob("*")) if p.is_file() and p.name != ".DS_Store" and "__pycache__" not in p.parts]
    forbidden = [n for line in intro.splitlines() if "Do not attach it" in line for n in re.findall(r"`input/([^`]+)`", line)]
    files, general = Files(step, folder), overrides.get("step", {})
    worksheets = [files.add(f"worksheets/{n}", folder / "answer-key" / n) for n in general.get("worksheets", [])]
    result = {"step": step, "title": re.sub(r"^# \S+ — ", "", title), "about": about.strip(),
              "setup": "\n\n".join(f"## {h}\n\n{b}" for h, b in found if h != "Scoring" and not SUB.match(h)), "scoring": scoring[0], "worksheets": worksheets, "subs": []}
    checks = checklist(folder / "answer-key" / general["checklist"], letters) if "checklist" in general else {}
    for m, body in subs:
        letter, rule = m[1], overrides.get(m[1], {})
        purpose = re.match(r"Purpose: (.+)\n*", body)
        if not purpose:
            raise BuildError(f"{step}{letter}: the sub-test should start with a line \"Purpose: ...\"")
        body = body[purpose.end():]
        if "files" not in rule and (vague := [n for n in inputs if not re.match(r"[a-z][-/]", n)]):
            raise BuildError(f"{step}{letter}: say in overrides.json which files to attach. Their names do not tell: {vague[:3]}")
        names = rule.get("files", [n for n in inputs if n[0] == letter])
        if bad := set(names) & set(forbidden):
            raise BuildError(f"{step}{letter}: the README says not to attach {sorted(bad)}")
        if rule.get("continues") and rule["continues"] not in letters[:letters.index(letter)]:
            raise BuildError(f"{step}{letter}: can only continue an earlier sub-test")
        key = answer_key(folder / "answer-key", letter, general.get("hide_keys", [])) if (folder / "answer-key").exists() else []
        result["subs"].append({"sub": letter, "title": m[2], "purpose": purpose[1].strip(), "body": body, "continues": rule.get("continues"), "chat": rule.get("chat"), "evidence": rule.get("evidence", False), "record": rule.get("record", False), "checklist": checks.get(letter, []),
                               "needs": general.get("needs", []) + rule.get("needs", []), "key": key, "files": [f for n in names for f in files.offer(n)],
                               "setup_files": [f for n in general.get("setup", []) + rule.get("setup", []) for f in files.offer(n)], "send": [files.messages(n) for n in rule.get("send", [])]})
    result["subs"] = in_running_order(result["subs"])
    return result, files.copy


def domains():
    """Read the domains and the column "Also needed" from the main README: {step: (domain, also needed)}."""
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    out, domain = {}, None
    for line in text[text.index("<!-- ui -->"):text.index("<!-- /ui -->")].splitlines():
        if line.startswith("### "):
            domain = line[4:]
        elif m := re.match(r"\| \[(UI-\d\d\.\d) .*\| (.*?) *\|$", line):
            out[m[1]] = (domain, m[2])
    return out


def check_needs(steps):
    """Everything that a sub-test needs must come before it."""
    seen = set()
    for t in steps:
        for s in t["subs"]:
            for need in s["needs"]:
                if need[:7] in {x["step"] for x in steps} and need not in seen:
                    raise BuildError(f"{t['step']}{s['sub']}: {need} comes later")
            seen.add(t["step"] + s["sub"])
        seen.add(t["step"])


def commit():
    git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True, check=True).stdout.strip()
    return git("rev-parse", "--short", "HEAD") + ("-modified" if git("status", "--porcelain", "--", "assistant-tests") else "")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--steps", nargs="+")
    p.add_argument("--out", type=Path, default=OUT)
    a = p.parse_args()
    overrides, about = json.loads((ROOT / "extension" / "overrides.json").read_text(encoding="utf-8")), domains()
    existing = sorted("-".join(d.name.split("-")[:2]) for d in UI.iterdir() if (d / "README.md").exists())
    try:
        if existing != sorted(about) or set(overrides) - set(existing):
            raise BuildError("the tables in README.md (build_index.py), overrides.json and assistant-tests/ name different steps")
        built = [build_step(s, overrides.get(s, {})) for s in a.steps or existing]
        for step, _ in built:
            step["domain"], step["also"] = about[step["step"]]
        check_needs([s for s, _ in built])
    except BuildError as e:
        sys.exit(f"build stopped: {e}")
    shutil.rmtree(a.out, ignore_errors=True)
    a.out.mkdir(parents=True)
    for _, files in built:
        for target, source in files.items():
            (a.out / target).parent.mkdir(parents=True, exist_ok=True)
            (a.out / target).write_bytes(source if isinstance(source, bytes) else source.read_bytes())
    steps = [s for s, _ in built]
    (a.out / "tests.json").write_text(json.dumps({"commit": commit(), "steps": steps}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(steps)} steps, {sum(len(s['subs']) for s in steps)} sub-tests")


if __name__ == "__main__":
    main()
