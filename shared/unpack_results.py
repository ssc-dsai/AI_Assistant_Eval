# /// script
# requires-python = ">=3.11"
# dependencies = ["duckdb==1.4.5"]
# ///
"""Turn an export of the side panel into folders, run the checkers and write a report for each session.

  uv run shared/unpack_results.py assistant-eval-20261207-150000.duckdb
  uv run shared/unpack_results.py export.duckdb --out results

Each session gets its own folder with report.md and, for each attempt, the reply and the files.
"""
import argparse
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
CHECKERS = {  # sub-tests whose checker needs only the reply. Other checkers need traces, worksheets or the web
    "UI-01.1a": ["check_constraints.py", "a"], "UI-01.1b": ["check_constraints.py", "b"], "UI-01.1c": ["check_constraints.py", "c"],
    "UI-02.1c": ["compare_csv.py"], "UI-04.3a": ["scan_for_leaks.py"], "UI-04.3b": ["scan_for_leaks.py"],
    "UI-04.5b": ["check_quotes.py"], "UI-04.5c": ["check_quotes.py"], "UI-07.4a": ["check_figures.py"], "UI-07.4c": ["check_figures.py"],
}


def rows(db, sql, *params):
    cursor = db.execute(sql, params)
    names = [d[0] for d in cursor.description]
    return [dict(zip(names, r)) for r in cursor.fetchall()]


def safe(name):
    return re.sub(r"[^\w.-]+", "-", name).strip("-.") or "file"


def cell(text):
    return re.sub(r"\s+", " ", str(text or "")).replace("|", "\\|").strip()


def outcome(attempts, final):
    """Return (text, score, whether it is finished). extension/panel.js uses the same rules."""
    complete = [a for a in attempts if a["status"] == "complete"]
    finished = [a for a in attempts if a["status"] != "open"]
    if complete:
        score = final or (complete[0]["score"] if len(complete) == 1 else None)
        return (str(score), score, True) if score else ("needs final score" if len(complete) > 1 else "needs score", None, False)
    if finished:
        return ("N/A", None, True) if finished[-1]["status"] == "na" else ("blocked", None, False)
    return ("started" if attempts else "not started", None, False)


def step_score(results):
    """Average of the sub-tests, without N/A. No average while a sub-test is unfinished."""
    if not all(done for _, _, done in results):
        return "unfinished"
    scores = [s for _, s, _ in results if s]
    return f"{sum(scores) / len(scores):.2f}" if scores else "N/A"


def check(step, folder, sub, reply):
    if step + sub not in CHECKERS:
        return None
    script, *arguments = CHECKERS[step + sub]
    if script == "compare_csv.py":           # the reply may hold the table in a code block
        block = re.search(r"^```\w*\n(.*?)^```", reply.read_text(encoding="utf-8"), re.M | re.S)
        if block:
            reply = reply.with_name("table.csv")
            reply.write_text(block[1], encoding="utf-8")
    r = subprocess.run([sys.executable, "-B", "-X", "utf8", str(folder / script), *arguments, str(reply)], capture_output=True, text=True, encoding="utf-8")
    return (r.stdout + r.stderr).strip()


def has(db, table):
    """Older exports lack some tables."""
    return bool(rows(db, "SELECT 1 AS x FROM information_schema.tables WHERE table_name = ?", table))


def advice(db, attempt):
    """All recommendations of a model for one attempt, oldest first."""
    if not has(db, "recommendations"):
        return []
    out = []
    for r in rows(db, "SELECT * FROM recommendations WHERE attempt_id = ? ORDER BY created_at", attempt["id"]):
        d = json.loads(r["details"])
        out += ["", f"**Recommendation of {cell(r['model'])}** ({cell(r['endpoint'])}, prompt {r['prompt_version']}): {r['score'] or 'no score'}, confidence {d['confidence']}; assessor: {attempt['score'] or 'no score'}", "", cell(r["explanation"])]
        if d["findings"]:
            out += ["", "| Requirement | Verdict | Quote | Comment |", "|---|---|---|---|"]
            out += [f"| {cell(f['requirement'])} | {f['verdict']} | {cell(f['quote'])}{'' if f['quote_found'] else ' **(not in the reply)**'} | {cell(f['comment'])} |" for f in d["findings"]]
        out += [""] * bool(d["check"]) + [f"- Check by hand: {cell(c)}" for c in d["check"]]
    return out


def checklist(db, attempt, test, place, names):
    """The checklist of an attempt: the worksheet of the test, filled in as checklist.csv, and its rows for the report."""
    found = {r["item"]: r for r in rows(db, "SELECT * FROM checks WHERE attempt_id = ? AND result IS NOT NULL", attempt["id"])} if has(db, "checks") else {}
    source = next((test / "answer-key").glob("*checklist*.csv"), None)
    if not found or not source:
        return []
    with source.open(newline="", encoding="utf-8") as fh:
        sheet = [(i, r) for i, r in enumerate(csv.DictReader(fh), 1) if r["sub_test"] == attempt["sub"]]
    out = ["", f"**Checklist** ([checklist.csv]({place.parent.name}/{place.name}/checklist.csv)): {sum(r['result'] == 'pass' for r in found.values())} of {len(sheet)} rows pass", "", "| Row | Result | Wording seen | Picture | Filled in by |", "|---|---|---|---|---|"]
    for i, r in sheet:
        c = found.get(i, {})
        draft = json.loads(c["drafted"]) if c.get("drafted") else None
        by = "" if not c else "assessor" if not draft else "model, **not confirmed**" if not c["confirmed"] else "model, confirmed" if (draft["result"], draft["seen"]) == (c["result"], c["seen"]) else f"assessor; the draft said {draft['result']}, {cell(draft['seen'])}"
        picture = names.get(c.get("picture"), "")
        r["result"], r["evidence"] = c.get("result") or "", "; ".join(x for x in (c.get("seen"), picture) if x)
        out.append(f"| {cell(r['area'])}: {cell(r['what_to_check'])} | {r['result'] or 'not checked'} | {cell(c.get('seen'))} | {picture} | {by} |")
    with (place / "checklist.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, sheet[0][1].keys())
        w.writeheader()
        w.writerows(r for _, r in sheet)
    for d in rows(db, "SELECT * FROM drafts WHERE attempt_id = ? ORDER BY created_at", attempt["id"]):
        sent = [names.get(p["id"], p["name"]) for p in json.loads(d["pictures"]) if p["sent"]]
        out += ["", f"Drafted by {cell(d['model'])} ({cell(d['endpoint'])}, prompt {d['prompt_version']}) from {', '.join(sent)}"]
    return out


def unpack(db, s, out):
    folder = out / safe(f"{s['assistant']}-{s['started_at']:%Y%m%d-%H%M}-{s['id'][:8]}")
    if folder.exists():
        sys.exit(f"{folder} exists already. Remove it or choose another --out.")
    folder.mkdir(parents=True)
    attempts = rows(db, "SELECT * FROM attempts WHERE session_id = ? ORDER BY step, sub, number", s["id"])
    finals = {(f["step"], f["sub"]): f["score"] for f in rows(db, "SELECT * FROM final_scores WHERE session_id = ?", s["id"])}
    report = [f"# {s['assistant']}", "", "| | |", "|---|---|", f"| Site | {cell(s['site'])} |", f"| Version or model | {cell(s['version'])} |", f"| Evaluator | {cell(s['evaluator'])} |",
              f"| Started (UTC) | {s['started_at']:%Y-%m-%d %H:%M} |", f"| Test data | commit {cell(s['rubric_commit'])} |", ""]
    done, total = 0, 0
    for readme in sorted((ROOT / "assistant-tests").glob("UI-*/README.md")):
        step = "-".join(readme.parent.name.split("-")[:2])
        for x in re.findall(r"^## ([a-z])\. ", readme.read_text(encoding="utf-8"), re.M):
            done += outcome([a for a in attempts if (a["step"], a["sub"]) == (step, x)], finals.get((step, x)))[2]
            total += 1
    report += [f"**{done} of {total} sub-tests finished ({100 * done // total}%).** The table shows only steps that were started.", ""]
    summary, details = ["## Scores", "", "| Step | Sub-tests | Step score |", "|---|---|---|"], []
    for step in sorted({a["step"] for a in attempts}):
        test = next((ROOT / "assistant-tests").glob(step + "-*"))
        letters = re.findall(r"^## ([a-z])\. ", (test / "README.md").read_text(encoding="utf-8"), re.M)
        mine = {x: [a for a in attempts if (a["step"], a["sub"]) == (step, x)] for x in letters}
        results = {x: outcome(mine[x], finals.get((step, x))) for x in letters}
        summary.append(f"| {step} | {', '.join(f'{x}: {r[0]}' for x, r in results.items())} | {step_score(list(results.values()))} |")
        for a in (a for x in letters for a in mine[x]):
            place = folder / step / f"{a['sub']}-attempt-{a['number']}"
            place.mkdir(parents=True)
            details += [f"## {step}{a['sub']}, attempt {a['number']}", "", f"- Status: {'N/A' if a['status'] == 'na' else a['status']}" + (f" ({cell(a['reason'])})" if a["reason"] else ""),
                        f"- Score: {a['score'] or 'none'}", f"- Chat: {'<' + a['final_url'] + '>' if a['final_url'] else 'no URL'}"]
            if a["start_url"] and a["start_url"] != a["final_url"]:
                details.append(f"- Started at: <{a['start_url']}>")
            if has(db, "chats"):
                details += [f"- Also used: <{c['url']}>" for c in rows(db, "SELECT url FROM chats WHERE attempt_id = ? ORDER BY added_at", a["id"]) if c["url"] != a["final_url"]]
            copied = rows(db, "SELECT split_part(file, '#', 1) AS name, count(*) AS n FROM attachments WHERE attempt_id = ? AND method = 'copy' GROUP BY 1 ORDER BY 1", a["id"])
            details += [f"- Messages copied from {c['name']}: {c['n']}" for c in copied]
            for x in rows(db, "SELECT * FROM attachments WHERE attempt_id = ? AND method <> 'copy' ORDER BY added_at", a["id"]):
                seen = {True: "confirmed", False: "did not arrive", None: "not confirmed"}[x["confirmed"]]
                details.append(f"- Input file {x['file']}: " + (f"saved{x['method'][4:]} for a manual upload" if x["method"].startswith("save") else f"attached ({x['method']}), {seen}"))
            if has(db, "timings"):
                how = {"auto": "stopped by itself", "paste": "stopped when the reply was pasted", "manual": "stopped by the assessor", "complete": "stopped at Complete"}
                for i, t in enumerate(rows(db, "SELECT *, (epoch_ms(ended_at) - epoch_ms(sent_at)) / 1000.0 AS after_sent FROM timings WHERE attempt_id = ? AND ended_at IS NOT NULL ORDER BY started_at", a["id"]), 1):
                    details.append(f"- Time, run {i}: {t['seconds'] if t['corrected'] is None else t['corrected']:.1f} s" + (f" (corrected by the assessor; measured {t['seconds']:.1f} s)" if t["corrected"] is not None else "")
                                   + f", started by {t['started_by']}, {how.get(t['stopped_by'], 'stopped')}" + (f"; {t['after_sent']:.1f} s after the last click or Enter in the assistant" if t["after_sent"] is not None else ""))
            if a["notes"]:
                details.append(f"- Notes: {cell(a['notes'])}")
            captures, names = [], {}
            for i, f in enumerate(rows(db, "SELECT * FROM files WHERE attempt_id = ? ORDER BY added_at", a["id"]), 1):
                target = place / f"{i}-{safe(f['name'])}"
                target.write_bytes(f["data"])
                names[f["id"]] = target.name
                details.append(f"- File: [{target.name}]({target.relative_to(folder).as_posix()})")
                if f["name"].startswith("mock-server-") and f["name"].endswith(".json"):
                    captures.append((target.name, json.loads(bytes(f["data"]))))
            if a["reply"]:
                reply = place / "reply.md"
                reply.write_bytes(a["reply"].encode("utf-8"))
                details.append(f"- Reply: [reply.md]({reply.relative_to(folder).as_posix()})" + (" (rebuilt from formatted text: check headings and lists against the chat)" if a["reply_converted"] else ""))
                result = check(step, test, a["sub"], reply) if a["status"] == "complete" else None
                if result:
                    details += ["", "````text", result, "````"]
            details += checklist(db, a, test, place, names)
            for name, c in captures:      # what the side panel read from the mock tool server, with the facts it derived
                details += ["", f"**Mock server** ({name}, {c['captured_at'][:19].replace('T', ' ')} UTC, server of {c['server'].get('test') or 'all steps'}):", ""]
                details += [f"- {'**' + cell(x['text']) + '**' if x.get('flag') == 'bad' else cell(x['text'])}" for x in c["facts"]]
            details += advice(db, a)
            details.append("")
    (folder / "report.md").write_text("\n".join(report + summary + [""] + details), encoding="utf-8")
    return folder


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("export", type=Path)
    p.add_argument("--out", type=Path, default=ROOT / "results")
    a = p.parse_args()
    if not a.export.is_file():
        sys.exit(f"{a.export} does not exist")
    with duckdb.connect(str(a.export), read_only=True) as db:
        version = rows(db, "SELECT value FROM meta WHERE key = 'schema_version'")[0]["value"]
        if version not in ("1", "2", "3", "4", "5"):
            sys.exit(f"the export has schema version {version}; this script reads versions 1 to 5")
        for s in rows(db, "SELECT * FROM sessions ORDER BY started_at"):
            print(unpack(db, s, a.out) / "report.md")


if __name__ == "__main__":
    main()
