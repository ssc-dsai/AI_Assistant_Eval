#!/usr/bin/env python3
"""Record the current stable version of a Python package, as the truth for test b.

  python3 capture_version.py pydantic fastapi polars

Reads pypi.org. Prints the version, its date and where to find the change log.
"""
import json
import sys
import urllib.request
from datetime import datetime, timezone

if len(sys.argv) < 2:
    sys.exit(__doc__)
print(f"Captured {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC")
for pkg in sys.argv[1:]:
    with urllib.request.urlopen(f"https://pypi.org/pypi/{pkg}/json", timeout=20) as r:
        d = json.load(r)
    v = d["info"]["version"]
    files = d["releases"].get(v) or [{"upload_time": "unknown"}]
    urls = d["info"].get("project_urls") or {}
    log = next((u for k, u in urls.items() if any(w in k.lower() for w in ("change", "release", "history"))), urls.get("Source") or d["info"]["project_url"])
    print(f"{pkg}: {v}, released {files[0]['upload_time'][:10]}, change log: {log}")
