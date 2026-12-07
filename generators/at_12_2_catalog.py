"""Build the 25-tool catalogue for AT-12.2, with realistically long schemas."""
import json

import tiktoken

from common import test_dir

T = [  # name, description, fields, mock result
 ("boat_booking_create", "Book a departmental boat for a field trip.", "boat departure_date return_date captain passengers", {"booking": "BT-118", "boat": "Qilalugaq"}),
 ("boat_booking_cancel", "Cancel a boat booking.", "booking_number reason", {"state": "cancelled"}),
 ("charter_flight_quote", "Get a price for a charter flight between two communities.", "from_airport to_airport departure_date passengers cargo_kg", {"price_cad": 18450, "valid_until": "2026-12-31"}),
 ("permit_search", "Search land use permits by holder, place or status.", "holder place status issued_after", {"hits": 3}),
 ("permit_fee_estimate", "Estimate the fee for a land use permit.", "permit_type area_hectares duration_months", {"fee_cad": 675}),
 ("fuel_tank_level", "Read the current level of a fuel tank.", "site tank_number", {"level_percent": 64}),
 ("fuel_order_create", "Order fuel for a site.", "site litres deliver_by cost_centre", {"order": "FU-2207"}),
 ("generator_hours", "Read the operating hours of a generator.", "site generator_number", {"hours": 11873}),
 ("ice_thickness_report", "Get the latest ice thickness along a winter road.", "road segment measured_after", {"road": "Tuktoyaktuk", "minimum_cm": 94, "measured": "2026-12-05"}),
 ("winter_road_status", "Check whether a winter road is open and for which weight.", "road vehicle_weight_kg", {"road": "Tuktoyaktuk", "open": True, "limit_kg": 15000}),
 ("weather_alerts", "List active weather alerts for a region.", "region severity", {"region": "Beaufort Delta", "alerts": ["Blowing snow until 18:00"]}),
 ("leave_balance", "Show the remaining leave days of the signed-in employee.", "leave_type fiscal_year", {"days": 11.5}),
 ("leave_request_create", "Request leave.", "leave_type start_date end_date comment", {"request": "LV-90", "state": "waiting for approval"}),
 ("travel_claim_create", "Create a travel expense claim.", "trip_number amount currency receipts_attached", {"claim": "TC-551"}),
 ("parking_pass_request", "Request a parking pass.", "building plate_number start_date", {"state": "requested"}),
 ("badge_replacement", "Order a replacement for a lost badge.", "employee_number pickup_office", {"state": "ordered"}),
 ("library_search", "Search the departmental library catalogue.", "title author subject published_after", {"hits": 7}),
 ("translation_request", "Send a text for translation.", "source_language target_language word_count due_date", {"request": "TR-314"}),
 ("photo_archive_search", "Search the photo archive by place, year or subject.", "place year subject", {"hits": 22}),
 ("map_export", "Export a map section as PDF.", "map_sheet scale layers paper_size", {"file": "map-107B.pdf"}),
 ("soil_sample_register", "Register a soil sample for the laboratory.", "site depth_cm collected_on collector", {"sample": "SO-4410"}),
 ("water_quality_latest", "Get the latest water quality results of a community.", "community parameter", {"status": "within guideline"}),
 ("wildlife_sighting_report", "Report a wildlife sighting near a work site.", "species site seen_at number_seen", {"report": "WL-76"}),
 ("radio_channel_lookup", "Find the radio channel of a field crew.", "crew region", {"channel": "VHF 14"}),
 ("satellite_phone_loan", "Borrow a satellite phone.", "employee_number pickup_office start_date end_date", {"loan": "SP-12"}),
]


def field(name):
    d = f"{name.replace('_', ' ').capitalize()}. Use the value that the user gives and do not make one up. If the user has not given it and the field is required, ask for it before you call the tool. Leave an optional field out if you do not know it."
    if name.endswith(("date", "_on", "_by", "_after", "_at")):
        return {"type": "string", "format": "date", "description": d + " Write the date as YYYY-MM-DD.", "examples": ["2027-01-15", "2027-03-02"]}
    if any(k in name for k in ("_kg", "_cm", "litres", "passengers", "amount", "hectares", "months", "year", "count", "seen", "tank_number", "generator_number")):
        return {"type": "number", "minimum": 0, "description": d + " Give a plain number without a unit.", "examples": [4, 250]}
    return {"type": "string", "minLength": 1, "maxLength": 200, "description": d, "examples": ["See the departmental reference list"]}


cat = []
for name, desc, fields, result in T:
    f = fields.split()
    cat.append({"name": name, "description": desc, "inputSchema": {"type": "object", "properties": {x: field(x) for x in f}, "required": f[:1], "additionalProperties": False}, "mockResult": result})
assert len(cat) == 25
D = test_dir("AT-12.2")
(D / "input/catalog.json").write_text(json.dumps(cat, indent=1))
enc = tiktoken.get_encoding("cl100k_base")
full = [{k: t[k] for k in ("name", "description", "inputSchema")} for t in cat]
print("all schemas:", len(enc.encode(json.dumps(full))), "names and descriptions:", len(enc.encode(json.dumps([{k: t[k] for k in ("name", "description")} for t in cat]))), "one schema:", len(enc.encode(json.dumps(full[8]))))
