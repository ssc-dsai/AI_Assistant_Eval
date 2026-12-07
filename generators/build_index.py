"""Write the table of tests in the main README from the test directories."""
import re

from common import ROOT, TESTS

DOMAINS = [("1. Prompting, multimodal and bilingual", 1, 3), ("2. Knowledge grounding and citations", 4, 5), ("3. Reasoning, tools and agent workflows", 6, 8), ("4. Harness architecture, reliability and operations", 9, 15),
           ("5. Governance, security and SSC alignment", 16, 17), ("6. Performance, capacity and model sizing", 18, 22)]
NEEDS = {  # what you need besides the files in the directory
    "mock server": "06.2 07.2 09.1 10.1 10.2 10.3 11.1 11.2 11.3 12.2 12.3 13.1 13.2 14.1 14.2 16.1 16.2 16.3 18.3 03.1".split(),
    "live web": "05.1 05.2 05.3 05.4".split(),
    "your logs or settings": "13.1 13.2 13.3 16.3 17.1 17.2 20.3 21.1 21.2 22.2".split(),
    "test page on your network": "05.4".split(),
    "API endpoint": "15.2 18.1 18.2 19.1 19.2 20.2 21.1 22.1".split(),
    "data from another test": "04.3 09.2 13.2 16.3 19.2 20.2 20.3 21.1 21.2 22.2".split(),
}
out = []
for name, lo, hi in DOMAINS:
    out += [f"### {name}", "", "| Test | Also needed |", "|---|---|"]
    for d in sorted(TESTS.iterdir()):
        m = re.match(r"AT-(\d\d)\.\d", d.name)
        if m and lo <= int(m[1]) <= hi:
            title = (d / "README.md").read_text(encoding="utf-8").splitlines()[0].lstrip("# ").replace(" — ", " ")
            out.append(f"| [{title}](tests/{d.name}/README.md) | {', '.join(k for k, v in NEEDS.items() if d.name[3:7] in v)} |")
    out.append("")
p = ROOT / "README.md"
s = p.read_text(encoding="utf-8")
a, b = s.index("<!-- tests -->"), s.index("<!-- /tests -->")
p.write_text(s[:a] + "<!-- tests -->\n\n" + "\n".join(out) + "\n" + s[b:], encoding="utf-8")
