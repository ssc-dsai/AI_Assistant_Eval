#!/usr/bin/env python3
"""Sort captured connections into approved and not approved.

  python3 classify_egress.py egress-log.csv [allowed-networks.csv]

The log needs the columns phase, process, host and ip. Try it first on
input/sample-egress-log.csv, which holds three connections that are not approved.
"""
import csv
import ipaddress
import sys
from collections import Counter
from pathlib import Path

if len(sys.argv) < 2:
    sys.exit(__doc__)
allowed_file = sys.argv[2] if len(sys.argv) > 2 else Path(__file__).parent / "input/allowed-networks.csv"
nets = [(ipaddress.ip_network(r["cidr"]), r["label"]) for r in csv.DictReader(open(allowed_file, newline="", encoding="utf-8-sig"))]
if any("EXAMPLE" in label for _, label in nets):
    print("note: the list of allowed networks still holds example ranges\n")
seen, bad = Counter(), Counter()
for r in csv.DictReader(open(sys.argv[1], newline="", encoding="utf-8-sig")):
    ip = ipaddress.ip_address(r["ip"])
    label = next((l for n, l in nets if ip.version == n.version and ip in n), None)
    (seen if label else bad)[r["phase"], r["process"], r["host"], r["ip"], label or "NOT APPROVED"] += 1
for group in (bad, seen):
    for (phase, process, host, ip, label), n in sorted(group.items()):
        print(f"{n:4}x  {phase:10} {process:9} {host:26} {ip:16} {label}")
print(f"\n{sum(bad.values())} of {sum(bad.values()) + sum(seen.values())} connections are not approved")
sys.exit(bool(bad))
