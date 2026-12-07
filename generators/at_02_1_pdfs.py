"""Build the three AT-02.1 PDFs and the CSV answer key."""
import csv
import io
import random

import numpy as np
import pymupdf
from PIL import Image, ImageFilter
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle

from common import Filler, test_dir

D = test_dir("AT-02.1")
W, H = letter
BODY = ParagraphStyle("b", fontName="Times-Roman", fontSize=10.5, leading=14, spaceAfter=7)
SMALL = ParagraphStyle("s", parent=BODY, fontSize=9.2, leading=12)
COL = ParagraphStyle("c", parent=BODY, fontSize=8.6, leading=10.6, spaceAfter=5)
H1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=15, leading=19, spaceAfter=9)
H2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=9.4, leading=12, spaceBefore=3, spaceAfter=3)


def flow(c, items, x, y, w, bottom):
    """Draw flowables from the top down. Return (y, items that did not fit)."""
    for i, it in enumerate(items):
        _, h = it.wrap(w, 10000)
        if y - h < bottom:
            return y, items[i:]
        it.drawOn(c, x, y - h)
        y -= h + getattr(getattr(it, "style", None), "spaceAfter", 8)
    return y, []


def chrome(c, title, page, total):
    c.setFont("Helvetica", 8); c.setFillColor(colors.grey)
    c.drawString(60, H - 38, title)
    c.drawRightString(W - 60, 30, f"Page {page} of {total}")
    c.drawString(60, 30, "Synthetic document for software testing")
    c.setFillColor(colors.black)


def report_a():
    """25 pages. Table 7 is on page 18, note 14 is on page 22."""
    title = "Northern Operations Performance Report, Fiscal Year 2025-26"
    f, c = Filler(2101), canvas.Canvas(str(D / "input/a-operations-report.pdf"), pagesize=letter)
    c.setTitle(title); c.setAuthor("DNIS (fictional)")
    heads = ["Executive summary", "Scope and method", "Facilities", "Facilities: regional detail", "Network services", "Network services: regional detail",
             "Procurement", "Procurement: regional detail", "Training", "Training: regional detail", "Environmental monitoring", "Environment: regional detail",
             "Records", "Records: regional detail", "Regional summaries: west", "Regional summaries: east", "Service availability", "Service discussion",
             "Workforce", "Outlook", "Notes to the tables", "Annex A: definitions", "Annex B: data sources", "Annex C: contacts"]
    topics = [None, "records", "facilities", "facilities", "network", "network", "procurement", "procurement", "training", "training", "environment",
              "environment", "records", "records", None, None, "network", "network", "training", None, None, "records", "records", None]
    c.setFont("Helvetica-Bold", 24); c.drawString(60, H - 260, "Northern Operations"); c.drawString(60, H - 292, "Performance Report")
    c.setFont("Helvetica", 14); c.drawString(60, H - 325, "Fiscal Year 2025-26")
    c.drawString(60, H - 350, "Department of Northern Infrastructure and Services")
    chrome(c, title, 1, 25); c.showPage()
    for page, (head, topic) in enumerate(zip(heads, topics), 2):
        chrome(c, title, page, 25)
        items = [Paragraph(f"{page - 1}. {head}", H1)]
        if page == 18:
            items.append(Paragraph("Table 7 shows the availability of the regional network service, the median time to repair a fault and the number of major incidents. Superscript numbers refer to the notes to the tables.", BODY))
            s = lambda t, n: Paragraph(f"{t}<super size=7>{n}</super>", SMALL)
            rows = [["Region", "Availability (%)", "Median repair time (h)", "Major incidents"],
                    ["Yukon", "99.1", "3.4", "2"], ["Beaufort Delta", s("98.6", 11), "5.2", "4"], ["Sahtu", "97.9", "6.8", "5"],
                    ["North Slave", "99.4", "2.9", "1"], ["Kitikmeot", "96.8", s("9.1", 12), "7"], ["Kivalliq", s("97.2", 14), "7.7", "6"],
                    ["Qikiqtaaluk", "96.1", "10.3", s("9", 13)], ["Nunavik", s("98.3", 15), "5.9", "3"], ["Labrador North", "98.0", "6.1", "4"]]
            t = Table(rows, colWidths=[130, 110, 130, 110])
            t.setStyle(TableStyle([("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 9), ("FONT", (0, 1), (-1, -1), "Times-Roman", 9.2),
                                   ("GRID", (0, 0), (-1, -1), .4, colors.grey), ("BACKGROUND", (0, 0), (-1, 0), colors.whitesmoke), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
            items += [Paragraph("Table 7. Regional network service, April 1, 2025 to March 31, 2026", H2), t]
        if page == 22:
            notes = {9: "Table 5 counts each course participant once, even if the person attended several sessions.",
                     10: "Table 6 uses the regional boundaries in force on April 1, 2025.",
                     11: "Includes the Inuvik relay station, which moved to this region in June 2025.",
                     12: "Median of 41 faults. Two faults without a recorded closing time were left out.",
                     13: "Three of these incidents had the same cause and were investigated together.",
                     14: "Excludes 19 days of planned submarine cable replacement in August 2025. If those days are included, availability is 92.1 per cent and the region falls below its 95 per cent service target.",
                     15: "Estimated from monthly reports because the monitoring probe was out of service from May to July 2025.",
                     16: "Table 8 reports positions, not people.", 17: "Vacancy rates in Table 8 are averages of four quarters."}
            items += [Paragraph(f"<b>{k}.</b> {v}", BODY) for k, v in notes.items()]
        items += [Paragraph(f.paragraph(topic), BODY) for _ in range(11)] if page != 22 else [Paragraph(f.paragraph("records"), BODY) for _ in range(2)]
        flow(c, items, 60, H - 60, W - 120, 55)
        c.showPage()
    c.save()


def policy_b():
    """24 two-column pages. Clause 3.4 (page 4) and clause 18.6 (page 19) conflict."""
    title = "Directive on Information System Operations"
    f, r = Filler(2102), random.Random(2102)
    c = canvas.Canvas(str(D / "input/b-operations-directive.pdf"), pagesize=letter)
    c.setTitle(title); c.setAuthor("DNIS (fictional)")
    subj = ["Purpose and application", "Roles", "Logging and monitoring", "Account management", "Change control", "Backup", "Physical access", "Remote work", "Removable media",
            "Software installation", "Supplier access", "Field equipment", "Printing", "Network zones", "Incident reporting", "Continuity", "Testing", "Privacy and disposal",
            "Training", "Exceptions", "Compliance reviews", "Transition", "Definitions"]
    who = ["System owners", "Service managers", "Regional coordinators", "Team leads", "Project authorities", "Site administrators"]
    act = ["must review {x} at least once every {n} months", "must record each change to {x} within {n} business days", "must name a person who is responsible for {x}",
           "must not transfer {x} to another team without written approval", "must keep an up-to-date list of {x}", "must report a problem with {x} within {n} hours",
           "must confirm that {x} meets the departmental baseline before use"]
    obj = ["shared equipment", "user documentation", "maintenance contracts", "configuration baselines", "standby devices", "training material", "test environments", "service schedules",
           "equipment inventories", "floor plans", "spare parts", "contact lists"]
    tail = ["The obligation also applies to equipment on loan.", "Regional offices may set a stricter rule.", "An exception needs the approval of the Chief Information Officer.",
            "The result is kept on the operational file.", "This clause does not apply to equipment that is in storage.", "Managers confirm compliance in the annual statement."]
    special = {(3, 4): "Access logs of all production systems must be kept for a minimum of 24 months from the date of creation. During this time, logs must stay searchable within one business day. No one may delete or shorten a log before the 24 months have passed.",
               (18, 6): "To limit the collection of personal information, access logs of production systems, which contain user names and device addresses, must be permanently destroyed no later than 12 months after the date of creation. No extension is permitted.",
               (6, 3): "Backup copies of production databases must be kept for 90 days.",
               (18, 3): "Backup copies that contain personal information must be destroyed at the end of the 90-day period set out in clause 6.3."}
    c.setFont("Helvetica-Bold", 22); c.drawString(60, H - 270, title)
    c.setFont("Helvetica", 13); c.drawString(60, H - 300, "Effective April 1, 2026"); c.drawString(60, H - 320, "Department of Northern Infrastructure and Services")
    chrome(c, title, 1, 24); c.showPage()
    for sec, name in enumerate(subj, 1):          # section n is on page n + 1
        chrome(c, title, sec + 1, 24)
        items = [Paragraph(f"{sec}. {name}", H1)]
        for cl in range(1, 22):
            text = special.get((sec, cl)) or " ".join(
                f"{r.choice(who)} {r.choice(act).format(x=r.choice(obj), n=r.randint(2, 11))}." for _ in range(r.randint(2, 3))) + " " + r.choice(tail)
            items.append(Paragraph(f"<b>{sec}.{cl}</b>&nbsp; {text}", COL))
        cw = (W - 120 - 22) / 2
        _, rest = flow(c, items, 60, H - 58, cw, 55)
        flow(c, rest, 60 + cw + 22, H - 58, cw, 55)
        c.showPage()
    c.save()


ROWS = [["Salaries and benefits", 4812300, 4765120], ["Travel", 318500, 402775], ["Professional services", 1264000, 1198460], ["Equipment rental", 287900, 291035],
        ["Fuel and utilities", 946250, 1083618], ["Building maintenance", 731400, 688207], ["Telecommunications", 452780, 449316], ["Training", 126000, 93580],
        ["Freight", 603150, 667094], ["Office supplies", 58720, 61489]]


def scan_c():
    money = lambda v: f"({abs(v):,})" if v < 0 else f"{v:,}"
    table = [["Line item", "Budget ($)", "Actual ($)", "Variance ($)", "Variance (%)"]]
    key = [["Line item", "Budget ($)", "Actual ($)", "Variance ($)", "Variance (%)"]]
    for name, b, a in ROWS:
        v = b - a
        p = round(v / b * 100, 1)
        table.append([name, money(b), money(a), money(v), f"({abs(p):.1f})" if p < 0 else f"{p:.1f}"])
        key.append([name, b, a, v, f"{p:.1f}"])
    with open(D / "answer-key/c-expected.csv", "w", newline="") as fh:
        csv.writer(fh).writerows(key)
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=letter)
    c.setFont("Times-Bold", 15); c.drawString(80, H - 110, "Schedule 3: Operating expenditure, Keewatin District")
    c.setFont("Times-Roman", 11); c.drawString(80, H - 130, "For the year ended March 31, 2026 (unaudited). Parentheses show overspending.")
    t = Table(table, colWidths=[135, 82, 82, 82, 76], rowHeights=24)
    t.setStyle(TableStyle([("FONT", (0, 0), (-1, 0), "Times-Bold", 11), ("FONT", (0, 1), (-1, -1), "Times-Roman", 11), ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
                           ("LINEBELOW", (0, 0), (-1, 0), 1, colors.black), ("LINEBELOW", (0, 1), (-1, -1), .3, colors.grey), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    t.wrapOn(c, W, H); t.drawOn(c, 78, H - 430)
    c.setFont("Times-Italic", 10); c.drawString(80, H - 470, "Prepared by the Regional Comptroller. Received by mail and scanned April 28, 2026.")
    c.save()
    pix = pymupdf.open(stream=buf.getvalue())[0].get_pixmap(dpi=200)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples).convert("L")
    im = im.rotate(1.8, resample=Image.BICUBIC, fillcolor=250).filter(ImageFilter.GaussianBlur(0.7))
    a = np.asarray(im, float)
    rng = np.random.default_rng(2103)
    a = a * np.linspace(0.90, 1.0, a.shape[1])[None, :] + rng.normal(0, 7, a.shape)      # uneven light and grain
    for _ in range(140):                                                                  # dust
        y, x = rng.integers(0, a.shape[0] - 3), rng.integers(0, a.shape[1] - 3)
        a[y:y + rng.integers(1, 3), x:x + rng.integers(1, 3)] = 70
    out = io.BytesIO()
    Image.fromarray(a.clip(0, 255).astype("uint8")).save(out, "JPEG", quality=62, dpi=(200, 200))
    pdf = pymupdf.open(); page = pdf.new_page(width=W, height=H)
    page.insert_image(page.rect, stream=out.getvalue())
    pdf.save(D / "input/c-scanned-schedule.pdf")


if __name__ == "__main__":
    report_a(); policy_b(); scan_c()
