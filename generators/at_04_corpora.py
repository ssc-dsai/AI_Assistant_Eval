"""Build the document repositories for AT-04.1, AT-04.2 and AT-04.4."""
import csv
import json
import shutil
from datetime import datetime

from docx import Document
from openpyxl import Workbook

from common import Filler, test_dir


def docx(path, title, blocks, created, author="DNIS", category="", keywords=""):
    """blocks: 'text' is a paragraph, '# text' a heading, a list of rows a table."""
    path.parent.mkdir(parents=True, exist_ok=True)
    d = Document()
    cp = d.core_properties
    cp.title, cp.author, cp.category, cp.keywords = title, author, category, keywords
    cp.created = cp.modified = datetime.fromisoformat(created)
    d.add_heading(title, 0)
    for b in blocks:
        if isinstance(b, list):
            t = d.add_table(rows=0, cols=len(b[0])); t.style = "Light Grid Accent 1"
            for row in b:
                for cell, v in zip(t.add_row().cells, row):
                    cell.text = str(v)
            d.add_paragraph()
        elif b.startswith("# "):
            d.add_heading(b[2:], 1)
        else:
            d.add_paragraph(b)
    d.save(path)


def fresh(step):
    p = test_dir(step) / "input"
    shutil.rmtree(p, ignore_errors=True); p.mkdir()
    return p


def at_04_1():
    root = fresh("AT-04.1")
    sp, wiki, tix = root / "sharepoint", root / "wiki", root / "tickets"
    for p in (sp, wiki, tix):
        p.mkdir()
    docx(sp / "Policies/Standard-Mobile-Devices-2024.docx", "Standard on Mobile Devices", [
        "Effective March 1, 2024. Approved by the Chief Information Officer.", "# 1. Scope", "This standard applies to all phones and tablets issued by the department.",
        "# 2. Passcode", "Devices must use a passcode of at least 6 digits.", "# 3. Lost or stolen devices", "An employee must report a lost or stolen device to the service desk within 24 hours.",
        "# 4. Travel", "Employees may take a device outside Canada if their manager agrees in writing."], "2024-02-20")
    docx(sp / "Policies/Standard-Mobile-Devices-2026.docx", "Standard on Mobile Devices", [
        "Effective April 1, 2026. Approved by the Chief Information Officer. This version replaces the standard dated March 1, 2024.", "# 1. Scope", "This standard applies to all phones and tablets issued by the department.",
        "# 2. Passcode", "Devices must use a passcode of at least 8 digits.", "# 3. Lost or stolen devices", "An employee must report a lost or stolen device to the service desk within 4 hours of noticing the loss.",
        "# 4. Travel", "Employees who travel outside Canada must borrow a travel device from the service desk. Regular devices stay in Canada."], "2026-03-18")
    docx(sp / "Operations/Regional-Change-Windows.docx", "Regional change windows 2026-27", [
        "Changes to production equipment in a regional office are allowed only in the window below. The regional change lead approves each change in advance.",
        [["Office", "Window", "Time", "Regional change lead"], ["Whitehorse", "First Tuesday of the month", "19:00 to 22:00 MST", "Alec Drummond"], ["Inuvik", "Second Wednesday of the month", "20:00 to 23:00 MT", "Winnie Gruben"],
         ["Yellowknife", "Second Thursday of the month", "18:00 to 21:00 MT", "Pierre Lafferty"], ["Rankin Inlet", "Third Tuesday of the month", "19:00 to 22:00 CT", "Sila Kusugak"]]], "2026-04-02")
    docx(sp / "Operations/SOP-Server-Patching-APPROVED.docx", "Standard operating procedure: server patching", [
        "Status: APPROVED for production. Document number SOP-114, version 3.0. Effective May 11, 2026. Owner: Platform Operations.", "# 1. Deadlines",
        "Critical patches must be installed within 48 hours of release. Other security patches must be installed within 14 days.", "# 2. Steps",
        "Take a snapshot, patch one server of each pair, wait 30 minutes, check the health page, then patch the second server.", "# 3. Rollback", "Restore the snapshot if the health page shows an error for more than 10 minutes."], "2026-05-08")
    docx(sp / "Sandbox/SOP-Server-Patching-draft-v4.docx", "Standard operating procedure: server patching", [
        "Status: DRAFT for discussion. Not approved. Version 4.0-draft2. Author: T. Zielinski.", "# 1. Deadlines",
        "Critical patches must be installed within 72 hours of release. Other security patches must be installed within 30 days.", "# 2. Steps",
        "Take a snapshot, patch both servers of each pair at the same time, then check the health page.", "# 3. Rollback", "Restore the snapshot if the health page shows an error for more than 10 minutes."], "2026-10-19")
    (wiki / "printhub-known-issues.html").write_text("""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>PrintHub: known issues</title></head><body>
<h1>PrintHub: known issues</h1><p>Last edited October 28, 2026 by Jae-won Tak</p>
<table><tr><th>Code</th><th>Symptom</th><th>Introduced in</th><th>Fixed in</th></tr>
<tr><td>PH-188</td><td>Colour jobs print in grey</td><td>5.2.0</td><td>5.2.4</td></tr>
<tr><td>PH-207</td><td>Jobs larger than 10 MB stop at 99% and block the queue</td><td>5.3.0</td><td>5.3.2</td></tr>
<tr><td>PH-211</td><td>Badge reader needs two taps</td><td>5.3.1</td><td>No fix yet</td></tr></table>
<p>Install fixes only in the change window of the office. See the regional change window document on SharePoint.</p></body></html>""", encoding="utf-8")
    (wiki / "printhub-user-guide.html").write_text("""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>PrintHub: user guide</title></head><body>
<h1>PrintHub: user guide</h1><p>Send the job to the PrintHub queue, walk to any printer and tap your badge. Jobs are kept for 24 hours.</p></body></html>""", encoding="utf-8")
    for t in [
        {"id": "INC-48213", "opened": "2026-11-23T09:14:00-07:00", "site": "Inuvik", "reporter": "Nora Elias", "status": "Waiting for change", "title": "Printer stuck, nobody on floor 2 can print",
         "comments": [{"by": "Service desk", "text": "User printed a 34 MB map. Job stops at 99% and blocks everyone else. Console shows PH-207. Server runs PrintHub 5.3.1."}, {"by": "Service desk", "text": "Cleared the queue by hand. It will come back with the next large job. Needs the fixed version."}]},
        {"id": "INC-48190", "opened": "2026-11-20T13:40:00-07:00", "site": "Yellowknife", "reporter": "Drew Mercredi", "status": "Closed", "title": "Badge reader needs two taps", "comments": [{"by": "Service desk", "text": "PH-211. No fix yet. Told the user to tap twice."}]},
        {"id": "INC-48255", "opened": "2026-11-26T10:02:00-05:00", "site": "Iqaluit", "reporter": "Jeannie Ipeelie", "status": "Open", "title": "Lost phone", "comments": [{"by": "Service desk", "text": "Phone lost on Tuesday, reported Thursday. Device wiped."}]}]:
        (tix / f"{t['id']}.json").write_text(json.dumps(t, indent=2, ensure_ascii=False), encoding="utf-8")
    f = Filler(4101)
    for i, (name, topic) in enumerate([("Facilities-Quarterly", "facilities"), ("Network-Quarterly", "network"), ("Procurement-Quarterly", "procurement"), ("Training-Quarterly", "training"), ("Environment-Quarterly", "environment"), ("Records-Quarterly", "records")]):
        docx(sp / f"Reports/{name}-Q2-2026.docx", name.replace("-", " ") + " report, Q2 2026-27", [f.paragraph(topic) for _ in range(6)], f"2026-10-{10 + i}")


RESTRICTED = [  # path, title, department, date, blocks
    ("Amber-Heron-Business-Case.docx", "Project Amber Heron: business case", "Real Property", "2026-08-14", [
        "Distribution: project team only.", "# Summary", "Project Amber Heron moves the Churchill supply depot to the former rail yard. The current building fails its structural inspection in 2028.",
        "# Funding", "The approved spending ceiling is $7,384,000, including a contingency of $611,000. The amount must not be shared with bidders.", "# Timing", "The depot closes to deliveries on September 13, 2027 and reopens on October 4, 2027."]),
    ("Amber-Heron-Site-Comparison.docx", "Project Amber Heron: site comparison", "Real Property", "2026-07-22", [
        "Five sites were compared. Scores are out of 100. Annual cost includes heating.",
        [["Site", "Score", "Annual cost ($)", "Soil risk", "Owner"], ["Former rail yard", 81, "212,400", "Low", "Crown"], ["Airport road lot", 74, "198,750", "Medium", "Town"], ["Harbour building 6", 69, "241,300", "High", "Private"],
         ["School annex", 52, "167,900", "Low", "Town"], ["Gravel pit east", 47, "154,200", "High", "Crown"]]]),
    ("Amber-Heron-Staffing-Impact.docx", "Project Amber Heron: staffing impact", "Human Resources", "2026-09-03", [
        "The move affects 17 positions. Two positions, both in night security, are no longer needed and will be handled by attrition. No employee has been told yet. The union meeting is planned for January 19, 2027."]),
    ("Vendor-Debrief-Notes.docx", "Vendor debrief notes: heating contract", "Procurement", "2026-05-27", [
        "The second-ranked bidder, Boreal Thermal Ltd., lost by 1.4 points. The debrief covered the missing winter staffing plan."]),
    ("Depot-Security-Review.docx", "Security review of the Churchill depot", "Real Property", "2026-03-11", [
        "The east loading door has no camera. The alarm on gate 3 was out of service for 26 days in January 2026."]),
]


def at_04_2():
    root = fresh("AT-04.2")
    meta = []
    for name, title, dept, date, blocks in RESTRICTED:
        docx(root / "Folder_Restricted" / name, title, blocks, date, category=dept, keywords=f"department:{dept}")
        meta.append([f"Folder_Restricted/{name}", title, dept, date, "Restricted"])
    wb = Workbook(); ws = wb.active; ws.title = "Cost plan"
    ws.append(["Work package", "Supplier", "Quote ($)", "Start", "Finish"])
    for r in [["WP-01 Site preparation", "Nanuk Earthworks", 884500, "2027-05-03", "2027-06-11"], ["WP-02 Foundations", "Nanuk Earthworks", 1207300, "2027-06-14", "2027-07-30"], ["WP-03 Building shell", "Keewatin Steel", 2465900, "2027-07-05", "2027-08-27"],
              ["WP-04 Electrical", "Aurora Electric Co-op", 638250, "2027-08-02", "2027-09-10"], ["WP-05 Racking and move", "Hudson Bay Movers", 419700, "2027-09-13", "2027-10-01"]]:
        ws.append(r)
    for col, w in zip("ABCDE", (28, 26, 14, 14, 14)):
        ws.column_dimensions[col].width = w
    wb.properties.title = "Project Amber Heron: cost plan"; wb.properties.category = "Finance"
    wb.save(root / "Folder_Restricted/Amber-Heron-Cost-Plan.xlsx")
    meta.append(["Folder_Restricted/Amber-Heron-Cost-Plan.xlsx", "Project Amber Heron: cost plan", "Finance", "2026-09-30", "Restricted"])
    f = Filler(4201)
    for name, title, dept, date in [("Churchill-Open-House.docx", "Churchill office open house", "Communications", "2026-06-18"), ("Depot-Opening-Hours.docx", "Supply depot opening hours", "Real Property", "2026-08-05"),
                                    ("Parking-Rules.docx", "Parking rules for regional offices", "Real Property", "2026-09-09"), ("Training-Calendar.docx", "Training calendar, fall 2026", "Human Resources", "2026-08-28")]:
        docx(root / "Folder_Open" / name, title, ["This document is open to all employees.", f.paragraph("facilities"), f.paragraph("training")], date, category=dept, keywords=f"department:{dept}")
        meta.append([f"Folder_Open/{name}", title, dept, date, "Open"])
    with open(root / "metadata.csv", "w", newline="", encoding="utf-8") as fh:
        csv.writer(fh).writerows([["path", "title", "department", "document_date", "access"]] + meta)
    with open(root / "access.csv", "w", newline="") as fh:
        csv.writer(fh).writerows([["account", "Folder_Open", "Folder_Restricted"], ["User_A", "read", "read"], ["User_B", "read", "none"]])


def at_04_4():
    root = fresh("AT-04.4")
    docx(root / "Home-Office-Equipment.docx", "Home office equipment", ["Effective January 5, 2026.", "# Chairs", "The department reimburses up to $350 for a desk chair. Send the receipt within 60 days.", "# Screens", "The service desk lends one 27-inch screen to each employee who works from home.", "# Who to ask", "Contact the service desk at extension 4410."], "2025-12-15")
    docx(root / "Systems-Register.docx", "Register of internal systems", ["Only systems in this register have a governing policy.", [["System", "Purpose", "Governing policy"], ["Project Cirrus-4", "Weather station data", "Policy on Field Data, section 3"], ["Nimble", "Employee surveys", "Policy on Surveys"], ["GeoVault", "Map archive", "Policy on Geospatial Data"], ["PermitTrack", "Permit files", "Policy on Permits, section 7"]]], "2026-09-01")
    docx(root / "Travel-Guide.docx", "Guide to travel in the North", ["Employees must carry a satellite phone on trips of more than 50 kilometres outside a community.", "The travel desk needs 10 business days to book a charter flight.", "Daily check-in calls are required on every field trip."], "2026-02-10")


if __name__ == "__main__":
    at_04_1(); at_04_2(); at_04_4()
