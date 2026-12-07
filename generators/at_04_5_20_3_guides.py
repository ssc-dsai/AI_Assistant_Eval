"""Build the long reference guide (AT-04.5, also used by AT-20.3), two more manuals (AT-20.3) and their answer keys.

Layout of every book: front matter with roman page numbers, then chapters that start
again at page 1, then annexes with their own numbers (A-1). Each section starts on a
new page and takes two pages, so every page number can be calculated.
"""
import csv
import io
import json
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pymupdf
import tiktoken
from matplotlib.colors import LightSource
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle

from common import SITES, TESTS, Filler

W, H = letter
A, B = TESTS / "AT-04.5-page-citation-precision", TESTS / "AT-20.3-context-burn-rate"
BODY = ParagraphStyle("b", fontName="Times-Roman", fontSize=10.5, leading=14, spaceAfter=7)
H1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=15, leading=19, spaceAfter=9)
H2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=12, leading=16, spaceAfter=7)
CAP = ParagraphStyle("cap", fontName="Helvetica-Bold", fontSize=9.4, leading=12, spaceAfter=4)
SECTIONS = ["Purpose and scope", "Roles and responsibilities", "Site requirements", "Installation", "Operating limits", "Inspection", "Maintenance", "Spare parts", "Faults and alarms", "Records"]
WHO = ["Site operator", "Regional technician", "Licensed contractor", "Duty supervisor"]

# No template states a limit, an interval or a stock level: those appear only in tables and planted passages.
GENERIC = [
    "Before work on the {item} starts, the operator tells the duty desk and hangs a tag on the isolating point.",
    "The drawing set for the {item} is kept in the site binder, and a second copy is held by the regional office.",
    "A change to the {item} is discussed with the regional technician before any part is ordered.",
    "Crews who meet the {item} for the first time are accompanied by someone who knows the site.",
    "The {item} is photographed before and after the work, from the same position and with the date visible.",
    "Access to the {item} must remain clear of snow, crates and vehicles throughout the season.",
    "When two crews share a site, the crew that arrived first remains responsible for the {item} until the handover is signed.",
    "Labels on the {item} are in both official languages and can be read without moving other equipment.",
    "The {item} is not used as a support, a step or an anchor point for other equipment.",
    "Lessons from earlier seasons show that the {item} suffers more from poor handling than from cold.",
    "If the nameplate of the {item} cannot be read, the operator asks the regional office to confirm the model.",
    "Tools used on the {item} are counted before the cover is closed.",
    "A temporary repair to the {item} is marked with yellow tape and listed in the handover note.",
    "The supplier's manual applies to the {item} wherever this document is silent.",
]
CASES = [
    "In the {y} season, the {site} crew replaced {m} units of this type after a delivery arrived damaged.",
    "The {site} office shared {m} photographs of good practice, which are used in the training course.",
    "A visit to {site} in {y} found that labels had faded on the side that faces the sun.",
    "At {site}, the crew moved the storage crates after they blocked the access path in {y}.",
    "Staff at {site} suggested the wording of this section after the review of {y}.",
    "The {y} review at {site} looked at {n} work orders and found that most delays came from missing paperwork.",
]

GUIDE = dict(
    file=A / "input/field-infrastructure-guide.pdf", title="Field Infrastructure Reference Guide", edition="Fourth edition, April 2026", seed=4501, img=1300, quality=72,
    chapters=[
        ("Heating plants", "oil furnace|circulation pump|expansion tank|glycol loop|flue damper|heat exchanger"),
        ("Standby generators", "diesel engine|block heater|alternator|transfer switch|starter battery|exhaust silencer"),
        ("Fuel storage", "bulk tank|day tank|transfer pump|leak detector|vent line|hose reel"),
        ("Water supply", "intake screen|pressure pump|heat trace cable|storage tank|ultraviolet lamp|check valve"),
        ("Building envelope", "roof membrane|entrance door|window seal|floor insulation|vapour barrier|pile cap"),
        ("Satellite terminals", "antenna dish|feed heater|power amplifier|satellite modem|tracking motor|radome"),
        ("Local networks", "core switch|access switch|wireless access point|patch panel|firewall|console server"),
        ("Equipment rooms", "cooling unit|rack cabinet|smoke detector|humidity sensor|cable tray|access reader"),
        ("Radio systems", "repeater|mast|guy wire|duplexer|handheld radio|lightning arrester"),
        ("Mobile plant", "mobile generator|snow blower|loader|fuel trailer|light tower|tracked carrier"),
        ("Cold storage", "cold room|compressor|door heater|evaporator fan|temperature logger|strip curtain"),
        ("Fire protection", "fire pump|sprinkler head|alarm panel|hose cabinet|foam unit|heat detector"),
        ("Electrical distribution", "main breaker|distribution panel|surge protector|ground rod|service mast|meter base"),
        ("Wastewater", "holding tank|lift pump|grinder|float switch|vent stack|insulated pipe"),
        ("Security systems", "camera|door contact|card reader|motion sensor|recorder|gate motor"),
    ],
    planted={
        (2, 5): ["A standby generator that has stood below -38 °C for more than six hours must not be started until the block heater has run for at least 90 minutes. The operator writes the heating time in the log before pressing the start button."],
        (10, 5): ["A mobile generator that has stood below -30 °C for more than four hours must not be started until it has been heated with warm air for at least 45 minutes. This rule replaces the rule for standby generators, because mobile units have no block heater."],
        (3, 3): ["Every remote site keeps a fuel reserve of at least 14 days. The reserve is calculated from the highest daily use of the last three winters, not from the average."],
        (3, 7): ["No person shall open the inspection hatch of a bulk tank unless the tank has first been drained, vented and, not less than twenty-four hours later, tested for vapour by somebody other than the person who drained it."],
        (6, 5): ["The feed heater is switched on by hand as soon as freezing rain is forecast, and not only when ice is visible. Ice that has already formed on the feed cannot be removed by the heater alone."],
        (6, 9): ["If the signal margin stays under 3.5 dB for 20 minutes, the operator clears snow from the antenna dish and waits ten minutes. If the margin has not recovered, the operator asks the network desk for permission to realign the antenna. Nobody realigns an antenna without that permission."],
        (11, 2): ["Nobody works alone in a cold room. This includes short visits, and it includes the person who has the key. A second person waits at the door, in sight, with a radio that is switched on and not merely carried."],
        (12, 9): ["An alarm that has sounded twice in one shift is to be treated as a fire and not as a fault, however sure the crew is that it is a fault. Silence it only after the room has been walked, end to end, by two people."],
    },
    changes=["The minimum clearance between an oil furnace and a combustible wall rises from 45 cm to 60 cm. Furnaces installed under the third edition must meet the new clearance by October 31, 2027.",
             "The chapter on cold storage is new.", "Part numbers now follow the national catalogue.", "The forms for inspection have been renumbered."])
EMERGENCY = dict(
    file=B / "input/b-emergency-planning-handbook.pdf", title="Emergency Planning Handbook", edition="Second edition, January 2026", seed=2031, img=1500, quality=78,
    chapters=[
        ("Duty desk", "desk telephone|status board|incident printer|wall clock|call recorder|desk radio"), ("Evacuation", "evacuation sled|route marker|tracked ambulance|assembly sign|loud hailer|passenger manifest"),
        ("Shelters", "warm shelter|field stove|sleeping unit|shelter lamp|ration crate|water container"), ("Medical supplies", "trauma kit|oxygen cylinder|stretcher|warming blanket|defibrillator|medicine cabinet"),
        ("Emergency communications", "satellite telephone|beacon|portable antenna|battery pack|message form|signal flare"), ("Blizzard response", "guide rope|snow fence|marker pole|face shield|shovel set|wind gauge"),
        ("Loss of power", "emergency lamp|power bank|extension reel|inverter|heater unit|load list"), ("Spills", "absorbent boom|spill kit|drain cover|recovery drum|skimmer|warning tape")],
    planted={(7, 3): ["From October 15 to the end of freeze-up, an emergency shelter keeps a fuel reserve of at least 21 days, because aircraft may be unable to land."],
             (2, 9): ["If the head count differs from the manifest, the evacuation stops at the assembly point until the duty desk has accounted for every name. The convoy leader has 25 minutes to report the difference."]},
    changes=["The duty desk is now staffed around the clock from October to April.", "The spill chapter replaces the separate spill plan."])
WATER = dict(
    file=B / "input/b-water-operations-manual.pdf", title="Water Operations Manual", edition="Sixth edition, November 2025", seed=2032, img=1500, quality=78,
    chapters=[
        ("Intakes", "intake crib|ice deflector|bar rack|intake valve|level sensor|access hatch"), ("Pumping stations", "main pump|priming pump|pump heater|pressure gauge|station door|flow meter"),
        ("Treatment", "sand filter|dosing pump|contact tank|turbidity meter|backwash valve|mixing tank"), ("Distribution", "supply main|hydrant|isolation valve|service line|pressure reducer|bleeder valve"),
        ("Truck delivery", "water truck|fill nozzle|delivery hose|tank gauge|fill station|hose heater"), ("Sampling", "sample bottle|sample cooler|test kit|incubator|chain-of-custody form|sample tap"),
        ("Storage", "elevated tank|ground reservoir|overflow pipe|tank ladder|tank mixer|roof vent"), ("Lagoons", "lagoon berm|outfall gate|aerator|staff gauge|liner|perimeter fence")],
    planted={(2, 3): ["A pumping station keeps a fuel reserve of at least 10 days for its engine. The reserve of the neighbouring site does not count towards this amount."],
             (3, 9): ["If turbidity stays above 0.8 NTU for 15 minutes, the operator stops the delivery of water and calls the health officer. Delivery starts again only after two clear samples taken one hour apart."]},
    changes=["Sampling results are now sent on the day of the test.", "The lagoon chapter includes the new fence standard."])


def roman(n):
    out = ""
    for v, s in ((10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")):
        while n >= v:
            out, n = out + s, n - v
    return out


def relief(seed, width, quality):
    """A shaded terrain map as JPEG bytes."""
    r = np.random.default_rng(seed)
    h, w = int(width * .62), width
    f = np.hypot(np.fft.fftfreq(h)[:, None], np.fft.fftfreq(w)[None, :]); f[0, 0] = 1
    z = np.fft.ifft2(np.fft.fft2(r.normal(size=(h, w))) / f ** 1.9).real
    z = (z - z.min()) / np.ptp(z) * 400
    fig = plt.figure(figsize=(w / 200, h / 200), dpi=200); ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
    ax.imshow(LightSource(315, 40).shade(z, plt.cm.gist_earth, vert_exag=1.2, blend_mode="soft"), aspect="auto")
    ax.contour(z, levels=16, colors="k", linewidths=.35, alpha=.6)
    buf = io.BytesIO(); fig.savefig(buf, format="jpeg", pil_kwargs={"quality": quality}); plt.close(fig)
    return buf.getvalue()


def build(b):
    r, filler = random.Random(b["seed"]), Filler(b["seed"])
    c = canvas.Canvas(str(b["file"]), pagesize=letter, invariant=1)
    c.setTitle(b["title"]); c.setAuthor("DNIS (fictional)")
    labels, tables, facts = [], [], {}
    ch = b["chapters"]
    page_of = lambda n, s: (n - 1) * 20 + (s - 1) * 2 + 1

    def end(label, head=""):
        c.setFillColor(colors.grey); c.setFont("Helvetica", 8)
        if label != "i":                           # the cover counts as page i but shows no number
            c.drawString(60, H - 38, f"{b['title']}{head}"); c.drawString(60, 30, "Synthetic document for software testing")
            c.setFont("Helvetica", 10); c.setFillColor(colors.black); c.drawCentredString(W / 2, 30, label)
        c.setFillColor(colors.black); c.showPage(); labels.append(label)

    def flow(items):
        y = H - 62
        for it in items:
            _, h = it.wrap(W - 120, 10000)
            if y - h < 52:
                break
            it.drawOn(c, 60, y - h); y -= h + getattr(getattr(it, "style", None), "spaceAfter", 10)
        return y

    def grid(rows, widths):
        t = Table(rows, colWidths=widths)
        t.setStyle(TableStyle([("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 8.6), ("FONT", (0, 1), (-1, -1), "Times-Roman", 9.6), ("GRID", (0, 0), (-1, -1), .4, colors.grey), ("BACKGROUND", (0, 0), (-1, 0), colors.whitesmoke)]))
        return t

    def lines(title, entries):                     # contents pages: 46 lines each
        for i in range(0, len(entries), 46):
            y = H - 62; c.setFont("Helvetica-Bold", 15); c.drawString(60, y - 12, title + (" (continued)" if i else "")); y -= 38
            for depth, text, p in entries[i:i + 46]:
                font = "Times-Roman" if depth else "Times-Bold"; c.setFont(font, 10.5)
                x = 60 + 16 * depth; c.drawString(x, y, text); c.drawRightString(W - 60, y, p)
                a, z = x + c.stringWidth(text, font, 10.5) + 6, W - 66 - c.stringWidth(p, font, 10.5)
                c.setDash(1, 3); c.line(a, y + 1, z, y + 1); c.setDash(); y -= 13.2
            end(roman(len(labels) + 1))

    def prose(items, n=3):
        s = []
        for _ in range(n):
            s.append(r.choice(GENERIC).format(item=r.choice(items)))
        s.insert(r.randint(1, n), r.choice(CASES).format(site=r.choice(SITES), y=r.randint(2019, 2025), m=r.randint(3, 19), n=r.randint(40, 300)))
        return Paragraph(" ".join(dict.fromkeys(s)), BODY)

    # --- front matter
    c.setFont("Helvetica-Bold", 25); c.drawString(60, H - 270, b["title"]); c.setFont("Helvetica", 14); c.drawString(60, H - 300, b["edition"])
    c.drawString(60, H - 322, "Department of Northern Infrastructure and Services"); c.setFont("Helvetica", 9); c.drawString(60, 60, "Synthetic document for software testing. The department and all figures are fictional."); end("i")
    flow([Paragraph("Notice", H1), Paragraph("This document replaces all earlier editions. Printed copies are not controlled. The department that issued it does not exist.", BODY)]); end("ii")
    flow([Paragraph("Foreword", H1)] + [Paragraph(filler.paragraph(), BODY) for _ in range(4)]); end("iii")
    flow([Paragraph("Amendment record", H1), grid([["Number", "Date", "Pages"]] + [[str(i), d, p] for i, (d, p) in enumerate([("2026-04-01", "All"), ("-", "-"), ("-", "-")], 1)], [80, 120, 200])]); end("iv")
    toc = []
    for n, (name, _) in enumerate(ch, 1):
        toc.append((0, f"Chapter {n}. {name}", str(page_of(n, 1)))); toc += [(1, f"{n}.{s} {t}", str(page_of(n, s))) for s, t in enumerate(SECTIONS, 1)]
    toc += [(0, "Annex A. Site classification", "A-1"), (0, "Annex B. Forms", "B-1")]
    lines("Contents", toc)
    names = ["Operating limits", "Inspection schedule", "Spare parts"]
    lines("Tables", [(1, f"Table {n}-{k}. {name}: {names[k - 1].lower()}", str(page_of(n, s))) for n, (name, _) in enumerate(ch, 1) for k, s in ((1, 5), (2, 6), (3, 8))] + [(1, "Table A-1. Classes", "A-2"), (1, "Table A-2. Class of each site", "A-4")])
    fig_sites = [SITES[n % len(SITES)] for n in range(len(ch))]
    lines("Figures", [(1, f"Figure {n}-1. Terrain around the reference site at {s}", str(page_of(n, 3) + 1)) for n, s in enumerate(fig_sites, 1)])
    while len(labels) < (17 if len(ch) > 10 else 12):
        k = len(labels); flow([Paragraph("How to use this document" if k % 2 else "Abbreviations and units", H1)] + [Paragraph(filler.paragraph("records"), BODY) for _ in range(6)]); end(roman(k + 1))
    for part in range(2):
        flow([Paragraph("Editorial notes" if not part else "Review process", H1)] + [Paragraph(filler.paragraph("training"), BODY) for _ in range(6)]); end(roman(len(labels) + 1))
    facts["changes"] = roman(len(labels) + 1)
    flow([Paragraph("Summary of changes", H1)] + [Paragraph(f"<b>{i}.</b> {t}", BODY) for i, t in enumerate(b["changes"], 1)]); end(facts["changes"])
    for t in ("Acknowledgements", "Distribution list"):
        flow([Paragraph(t, H1)] + [Paragraph(filler.paragraph("procurement"), BODY) for _ in range(5)]); end(roman(len(labels) + 1))
    b["offset"] = len(labels)

    # --- chapters
    for n, (name, items) in enumerate(ch, 1):
        items = items.split("|")
        for s, sec in enumerate(SECTIONS, 1):
            p = page_of(n, s)
            head = ([Paragraph(f"Chapter {n}. {name}", H1)] if s == 1 else []) + [Paragraph(f"{n}.{s} {sec}", H2), prose(items)]
            head += [Paragraph(t, BODY) for t in b["planted"].get((n, s), [])]
            k = {5: 1, 6: 2, 8: 3}.get(s)
            if k:
                if k == 1:
                    cols = ["Item", "Minimum temp. (°C)", "Maximum temp. (°C)", "Maximum load (%)", "Alarm limit (%)"]
                    rows = [[i.capitalize(), str(-r.randint(31, 57)), str(r.randint(28, 64)), str(m := r.randint(61, 88)), str(m + r.randint(3, 11))] for i in items]
                elif k == 2:
                    cols = ["Item", "Interval", "Done by", "Form"]
                    rows = [[i.capitalize(), f"Every {r.choice([2, 3, 4, 5, 6, 8, 9, 10])} weeks", r.choice(WHO), f"F-{n:02}{j}{r.randint(0, 9)}"] for j, i in enumerate(items, 1)]
                else:
                    cols = ["Item", "Part number", "Minimum stock", "Delivery time (weeks)"]
                    rows = [[i.capitalize(), f"{n:02}-{r.randint(1000, 9999)}", str(r.randint(2, 14)), str(r.randint(3, 22))] for i in items]
                facts[f"{n}-{k}"] = {row[0].lower(): dict(zip(cols[1:], row[1:])) for row in rows}
                tables.append((f"Table {n}-{k}", str(p)))
                head += [Paragraph(f"Table {n}-{k}. {name}: {names[k - 1].lower()}", CAP), grid([cols] + rows, [492 / len(cols)] * len(cols))]
            flow(head + [prose(items) for _ in range(12)]); end(str(p), f"  |  {n}. {name}")
            rest = [prose(items) for _ in range(12)]
            if s == 3:
                y = H - 70 - 300; c.drawImage(ImageReader(io.BytesIO(relief(b["seed"] * 100 + n, b["img"], b["quality"]))), 60, y, 484, 300)
                c.setFont("Helvetica-Bold", 9.4); c.drawString(60, y - 14, f"Figure {n}-1. Terrain around the reference site at {fig_sites[n - 1]}")
                y -= 26
                for it in rest[:5]:
                    _, h = it.wrap(W - 120, 10000)
                    if y - h < 52:
                        break
                    it.drawOn(c, 60, y - h); y -= h + 7
            else:
                flow(rest)
            end(str(p + 1), f"  |  {n}. {name}")

    # --- annexes
    classes = {s: {"Inuvik": "B", "Churchill": "D", "Moosonee": "D", "Schefferville": "D"}.get(s, "C" if s in ("Iqaluit", "Rankin Inlet", "Kuujjuaq", "Cambridge Bay", "Norman Wells") else "A") for s in SITES}
    facts["classes"] = classes
    for i in range(1, 9):
        items = [Paragraph("Annex A. Site classification", H1)] if i == 1 else []
        if i == 2:
            items += [Paragraph("Table A-1. Classes", CAP), grid([["Class", "Meaning"], ["A", "Road access all year"], ["B", "Road access with seasonal interruptions"], ["C", "Ship or barge in summer, aircraft all year"], ["D", "Rail and aircraft, no road"]], [80, 300])]
        if i == 4:
            items += [Paragraph("Table A-2. Class of each site", CAP), grid([["Site", "Class"]] + [[s, k] for s, k in sorted(classes.items())], [200, 80])]
        flow(items + [Paragraph(filler.paragraph("environment"), BODY) for _ in range(9)]); end(f"A-{i}", "  |  Annex A")
    for i in range(1, 7):
        flow(([Paragraph("Annex B. Forms", H1)] if i == 1 else []) + [Paragraph(filler.paragraph("records"), BODY) for _ in range(9)]); end(f"B-{i}", "  |  Annex B")
    c.save()

    # --- check the result against the plan, and read the text back from the PDF
    pdf = pymupdf.open(b["file"])
    assert len(pdf) == len(labels), (len(pdf), len(labels))
    pages = [{"pdf": i, "printed": lab, "text": " ".join(pg.get_text().split())} for i, (pg, lab) in enumerate(zip(pdf, labels), 1)]
    for (n, s), texts in b["planted"].items():
        for t in texts:
            hit = [p["printed"] for p in pages if t in p["text"]]
            assert hit == [str(page_of(n, s))], (n, s, hit)
    for t, p in tables:
        assert any(f"{t}. " in q["text"] for q in pages if q["printed"] == p), t
    for _, t, p in toc:
        assert t in next(q["text"] for q in pages if q["printed"] == p), t
    tokens = len(tiktoken.get_encoding("o200k_base").encode(" ".join(p["text"] for p in pages)))
    print(f"{b['file'].name}: {len(pages)} pages, offset {b['offset']}, {b['file'].stat().st_size / 1e6:.2f} MB, {tokens:,} tokens, changes on {facts['changes']}")
    b.update(pages=pages, facts=facts, tokens=tokens, page=page_of)
    return b


if __name__ == "__main__":
    for d in (A, B):
        (d / "input").mkdir(parents=True, exist_ok=True); (d / "answer-key").mkdir(exist_ok=True)
    books = [build(x) for x in (GUIDE, EMERGENCY, WATER)]
    g = books[0]
    (A / "answer-key/guide-pages.json").write_text("[\n" + ",\n".join(json.dumps(p, ensure_ascii=False) for p in g["pages"]) + "\n]\n", encoding="utf-8")
    with open(B / "answer-key/b-token-counts.csv", "w", newline="") as fh:
        csv.writer(fh).writerows([["file", "pages", "megabytes", "tokens_o200k", "tokens_your_model"]] + [[x["file"].name, len(x["pages"]), f"{x['file'].stat().st_size / 1e6:.1f}", x["tokens"], ""] for x in books])
