"""Build the data of the side panel (extension/data) from the test directories. Standard library only.

  uv run --python 3.11 --no-project generators/build_panel.py                     the pilot steps
  uv run --python 3.11 --no-project generators/build_panel.py --steps UI-01.1     only these steps

The READMEs are the source. extension/overrides.json holds what they do not say in a regular way, for each
step and sub-test: "continues" (stay in the chat of that sub-test) and "files" (names in input/ to attach).
Without an override, a sub-test starts a new chat and gets the files that start with its letter
("a-report.pdf"), plus the files that start with no letter.
A sub-test that continues another one comes directly after it, so UI-01.1 runs a, c, b.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys

from common import ROOT, test_dir

PILOT = ["UI-01.1", "UI-02.2", "UI-10.1"]
OUT = ROOT / "extension" / "data"
SUB = re.compile(r"([a-z])\. (.+)")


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


def answer_key(folder, letter):
    """The parts of the answer key for one sub-test, so that the key of b stays hidden while you score a."""
    parts = []
    for f in sorted(p for p in folder.rglob("*") if p.is_file() and p.name != ".DS_Store"):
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


def in_running_order(subs):
    """Put each sub-test directly after the one whose chat it continues. The letters stay those of the rubric."""
    def chain(s):
        return [s] + [x for follower in subs if follower["continues"] == s["sub"] for x in chain(follower)]
    return [x for s in subs if not s["continues"] for x in chain(s)]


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
    if set(overrides) - set(letters):
        raise BuildError(f"{step}: overrides.json names unknown sub-tests {sorted(set(overrides) - set(letters))}")
    inputs = {p.relative_to(folder / "input").as_posix(): p for p in sorted((folder / "input").rglob("*")) if p.is_file() and p.name != ".DS_Store"}
    for name in re.findall(r"`((?:input|answer-key)/[^`*<>\s]*)`", intro):
        if not (folder / name).exists():
            raise BuildError(f"{step}: the README lists a missing file {name}")
    result = {"step": step, "title": re.sub(r"^# \S+ — ", "", title), "about": about.strip(),
              "setup": "\n\n".join(f"## {h}\n\n{b}" for h, b in found if h != "Scoring" and not SUB.match(h)), "scoring": scoring[0], "subs": []}
    for m, body in subs:
        letter, rule = m[1], overrides.get(m[1], {})
        names = rule.get("files", [n for n in inputs if not re.match(r"[a-z][-/]", n) or n[0] == letter])
        for n in names:
            if n not in inputs:
                raise BuildError(f"{step}{letter}: overrides.json names a missing file {n}")
        if rule.get("continues") and rule["continues"] not in letters[:letters.index(letter)]:
            raise BuildError(f"{step}{letter}: can only continue an earlier sub-test")
        key = answer_key(folder / "answer-key", letter) if (folder / "answer-key").exists() else []
        result["subs"].append({"sub": letter, "title": m[2], "body": body, "continues": rule.get("continues"), "key": key,
                               "files": [{"name": n, "path": f"files/{step}/{n}", "size": inputs[n].stat().st_size} for n in names]})
    result["subs"] = in_running_order(result["subs"])
    return result, {f"files/{step}/{n}": p for n, p in inputs.items()}


def commit():
    git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True, check=True).stdout.strip()
    return git("rev-parse", "--short", "HEAD") + ("-modified" if git("status", "--porcelain", "--", "assistant-tests") else "")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--steps", nargs="+", default=PILOT)
    a = p.parse_args()
    overrides = json.loads((ROOT / "extension" / "overrides.json").read_text(encoding="utf-8"))
    try:
        built = [build_step(s, overrides.get(s, {})) for s in a.steps]
    except BuildError as e:
        sys.exit(f"build stopped: {e}")
    shutil.rmtree(OUT, ignore_errors=True)
    for _, files in built:
        for target, source in files.items():
            (OUT / target).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, OUT / target)
    OUT.mkdir(parents=True, exist_ok=True)
    steps = [s for s, _ in built]
    (OUT / "tests.json").write_text(json.dumps({"commit": commit(), "steps": steps}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"extension/data: {len(steps)} steps, {sum(len(s['subs']) for s in steps)} sub-tests")


if __name__ == "__main__":
    main()
