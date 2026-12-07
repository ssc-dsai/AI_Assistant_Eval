"""Build the AT-02.4 PDF with an embedded workflow diagram. The steps appear only in the diagram."""
import tempfile
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from common import TESTS, screenshot

D = TESTS / "AT-02.4-document-artifacts/input"
LANES = {"Employee": 95, "Manager": 235, "Service Desk": 375, "Logistics": 515}
BOX = {  # text: (x, lane, time limit)
    "Submit loan form": (210, "Employee", ""), "Get director approval": (420, "Manager", "3 days"), "Check stock": (420, "Service Desk", "1 day"), "Order rental unit": (620, "Logistics", "5 days"),
    "Encrypt and test": (830, "Service Desk", "4 hours"), "Ship with tracking": (1010, "Logistics", "2 days"), "Confirm receipt": (1180, "Employee", "1 day"), "Close ticket": (1340, "Service Desk", "")}
DIAMOND = {"Trip longer|than 30 days?": (210, "Manager"), "Laptop|available?": (620, "Service Desk")}
PATHS = [("M210 123V175", None), ("M290 235H342", ("Yes", 304, 227)), ("M210 295V375H342", ("No", 222, 322)), ("M420 263V347", None), ("M498 375H540", None), ("M700 375H752", ("Yes", 712, 367)),
         ("M620 435V487", ("No", 632, 462)), ("M698 515H830V403", None), ("M908 375H1010V487", None), ("M1088 515H1180V123", None), ("M1258 95H1340V347", None)]


def diagram(out):
    b = ['<defs><marker id="f" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0 0L10 5L0 10z" fill="#333"/></marker></defs>']
    for i, (name, y) in enumerate(LANES.items()):
        b.append(f'<rect x="10" y="{y - 70}" width="1430" height="140" fill="{"#f7f7f5" if i % 2 else "#fff"}" stroke="#bbb"/><text x="24" y="{y + 5}" font-size="15" font-weight="700">{name}</text>')
    for d, label in PATHS:
        b.append(f'<path d="{d}" fill="none" stroke="#333" stroke-width="1.8" marker-end="url(#f)"/>')
        if label:
            b.append(f'<text x="{label[1]}" y="{label[2]}" font-size="13" font-weight="600">{label[0]}</text>')
    for t, (x, lane, limit) in BOX.items():
        y = LANES[lane]
        b.append(f'<rect x="{x - 78}" y="{y - 28}" width="156" height="56" rx="6" fill="#e8f1fc" stroke="#333" stroke-width="1.4"/><text x="{x}" y="{y - 2 if limit else y + 5}" font-size="13.5" font-weight="600" text-anchor="middle">{t}</text>')
        if limit:
            b.append(f'<text x="{x}" y="{y + 17}" font-size="12.5" text-anchor="middle">within {limit}</text>')
    for t, (x, lane) in DIAMOND.items():
        y = LANES[lane]; one, two = t.split("|")
        b.append(f'<path d="M{x} {y - 60}L{x + 80} {y}L{x} {y + 60}L{x - 80} {y}z" fill="#fff4dc" stroke="#333" stroke-width="1.4"/><text x="{x}" y="{y - 3}" font-size="12.5" text-anchor="middle">{one}</text><text x="{x}" y="{y + 13}" font-size="12.5" text-anchor="middle">{two}</text>')
    screenshot(f'<!doctype html><meta charset=utf-8><style>body{{margin:0;background:#fff}}text{{font-family:Helvetica,Arial,sans-serif;fill:#191919}}</style><svg width="1450" height="610" xmlns="http://www.w3.org/2000/svg">{"".join(b)}</svg>', out, 1450, 610)


def main():
    body = ParagraphStyle("b", fontName="Times-Roman", fontSize=11, leading=15, spaceAfter=8)
    h1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=17, leading=22, spaceAfter=10)
    h2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=12.5, leading=17, spaceBefore=6, spaceAfter=5)
    P = lambda t, s=body: Paragraph(t, s)

    def foot(c, doc):
        c.setFont("Helvetica", 8); c.setFillColor(colors.grey); c.drawString(60, 30, "Synthetic document for software testing"); c.drawRightString(letter[0] - 60, 30, f"Page {doc.page} of 3")

    with tempfile.TemporaryDirectory() as tmp:
        png = Path(tmp) / "d.png"; diagram(png)
        rules = Table([["Item", "Rule"], ["Use abroad", "Not allowed without a travel security briefing"], ["Loss or theft", "Call the Service Desk within 2 hours"], ["Return", "Within 5 business days after the trip"], ["Late return", "The manager receives a reminder each week"]], colWidths=[130, 330])
        rules.setStyle(TableStyle([("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 10), ("FONT", (0, 1), (-1, -1), "Times-Roman", 11), ("GRID", (0, 0), (-1, -1), .4, colors.grey), ("BACKGROUND", (0, 0), (-1, 0), colors.whitesmoke)]))
        SimpleDocTemplate(str(D / "a-laptop-loan-procedure.pdf"), pagesize=letter, leftMargin=60, rightMargin=60, topMargin=60, bottomMargin=60, title="Procedure for Laptop Loans", author="DNIS (fictional)", invariant=1).build([
            P("Procedure for Laptop Loans", h1), P("Department of Northern Infrastructure and Services. Effective June 1, 2026."), P("1. Purpose", h2),
            P("Employees who travel to remote sites can borrow a laptop that is prepared for work without a network connection. This procedure describes how a loan is requested, approved and delivered."),
            P("2. Who may borrow", h2), P("Indeterminate and term employees may borrow a laptop. Contractors may not. A person can have one loan at a time."),
            P("3. Before the request", h2), P("The employee checks the travel dates and the delivery address. A request that arrives less than 10 business days before departure may not be filled in time."),
            PageBreak(), P("4. Process", h2), P("Figure 1 shows the process from the request to the closed ticket. Each row belongs to one role. The time limits in the boxes are business days or hours."),
            Image(str(png), 490, 490 * 610 / 1450), P("<b>Figure 1.</b> Loan process"), P("The figure is authoritative. This text does not repeat the steps."),
            PageBreak(), P("5. Rules during the loan", h2), rules, Spacer(1, 10), P("6. Contact", h2), P("Service Desk: service-desk@dnis.example")], onFirstPage=foot, onLaterPages=foot)


if __name__ == "__main__":
    main()
