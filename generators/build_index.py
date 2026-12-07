"""Write the two tables of tests in the main README from the test directories."""
from common import API, ROOT, UI

PARTS = {  # marker in the README: (directory, [(heading, first and last criterion)])
    "ui": (UI, [("UI-1. Prompting, multimodal and bilingual", 1, 3), ("UI-2. Knowledge grounding and citations", 4, 5), ("UI-3. Reasoning, tools and agent workflows", 6, 8),
                ("UI-4. Harness architecture, reliability and operations", 9, 15), ("UI-5. Governance, security and SSC alignment", 16, 17)]),
    "api": (API, [("API-1. Performance, capacity and model sizing", 1, 5), ("API-2. Regression testing and API controls", 6, 6)]),
}
NEEDS = {  # what you need besides the files in the directory
    "mock server": "UI-03.1 UI-06.2 UI-07.2 UI-09.1 UI-10.1 UI-10.2 UI-10.3 UI-11.1 UI-11.2 UI-11.3 UI-12.2 UI-12.3 UI-13.1 UI-13.2 UI-14.1 UI-14.2 UI-16.1 UI-16.2 UI-16.3 API-01.3 API-06.2",
    "live web": "UI-05.1 UI-05.2 UI-05.3 UI-05.4",
    "your logs or settings": "UI-09.4 UI-13.1 UI-13.2 UI-13.3 UI-16.3 UI-17.1 UI-17.2 API-01.3 API-04.1 API-04.2 API-05.2 API-06.2",
    "test page on your network": "UI-05.4",
    "data from another test": "UI-04.3 UI-09.2 UI-09.4 UI-13.2 UI-16.3 API-02.2 API-03.2 API-04.1 API-04.2 API-05.2",
    "GPU server access": "API-04.1 API-04.2",
}
p = ROOT / "README.md"
s = p.read_text(encoding="utf-8")
for mark, (root, domains) in PARTS.items():
    out = []
    for name, lo, hi in domains:
        out += [f"### {name}", "", "| Test | Also needed |", "|---|---|"]
        for d in sorted(root.iterdir()):
            if not (d / "README.md").exists():
                continue
            step = "-".join(d.name.split("-")[:2])
            if lo <= int(step.split("-")[1][:2]) <= hi:
                title = (d / "README.md").read_text(encoding="utf-8").splitlines()[0].lstrip("# ").replace(" — ", " ")
                out.append(f"| [{title}]({root.name}/{d.name}/README.md) | {', '.join(k for k, v in NEEDS.items() if step in v.split())} |")
        out.append("")
    a, b = s.index(f"<!-- {mark} -->"), s.index(f"<!-- /{mark} -->")
    s = s[:a] + f"<!-- {mark} -->\n\n" + "\n".join(out) + "\n" + s[b:]
p.write_text(s, encoding="utf-8")
