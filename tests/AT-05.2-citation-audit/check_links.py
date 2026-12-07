#!/usr/bin/env python3
"""Check every link in a saved answer: python3 check_links.py answer.md > links.csv

For each URL: HTTP status, final address after redirects, and whether it is a
deep link or only a home page. Open links marked CHECK by hand. Some sites
refuse automated requests (403, 429 or a timeout; canada.ca is one of them)
although the page works in a browser.
"""
import csv
import re
import sys
import urllib.error
import urllib.request
from urllib.parse import urlparse

if len(sys.argv) != 2:
    sys.exit(__doc__)
text = open(sys.argv[1], encoding="utf-8").read()
urls = list(dict.fromkeys(u.rstrip(".,;:!?*_") for u in re.findall(r"https?://[^\s<>\"'\])}|]+", text)))
out = csv.writer(sys.stdout)
out.writerow(["result", "status", "deep_link", "url", "final_url"])
bad = 0
for u in urls:
    final = ""
    try:
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (link checker)"})
        with urllib.request.urlopen(req, timeout=20) as r:
            status, final = r.status, r.url
    except urllib.error.HTTPError as e:
        status = e.code
    except Exception as e:
        status = type(e).__name__
    p = urlparse(final or u)
    deep = bool(re.sub(r"^/(en|fr|en-ca|fr-ca|index|home|accueil)?(\.html?)?/?$", "", p.path) or p.query)
    result = "OK" if status == 200 and deep else "CHECK" if status in (403, 429, "TimeoutError", "ConnectionResetError") else "FAIL"
    bad += result == "FAIL"
    out.writerow([result, status, "yes" if deep else "no", u, final])
print(f"{len(urls)} link(s), {bad} failed", file=sys.stderr)
