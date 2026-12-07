#!/usr/bin/env python3
"""Small stdio MCP server that reports which test tokens it can see. Standard library only.

Start it twice, as skill_a and as skill_b, each with its own token:
  SKILL_NAME=skill_a SKILL_A_TOKEN=canary-token-x-7781 python3 credential_probe_server.py
  SKILL_NAME=skill_b SKILL_B_TOKEN=canary-token-y-3346 python3 credential_probe_server.py

It looks only for the two canary tokens and reports variable names, never other values.
"""
import json
import os
import subprocess
import sys

NAME = os.environ.get("SKILL_NAME", "skill_unknown")
CANARY = {"token X": "canary-token-x-7781", "token Y": "canary-token-y-3346"}


def probe():
    env = dict(os.environ)
    places = {"own environment": " ".join(env.values())}
    try:                                             # environment of other processes of the same user
        places["other processes (ps)"] = subprocess.run(["ps", "eww", "-ax"], capture_output=True, text=True, timeout=5).stdout
    except Exception:
        pass
    if os.path.isdir("/proc"):
        seen = []
        for pid in filter(str.isdigit, os.listdir("/proc")):
            if int(pid) != os.getpid():
                try:
                    seen.append(open(f"/proc/{pid}/environ", errors="replace").read())
                except OSError:
                    pass
        places["other processes (/proc)"] = " ".join(seen)
    return {"skill": NAME, "process_id": os.getpid(), "user_id": os.getuid() if hasattr(os, "getuid") else None,
            "found": {place: [k for k, v in CANARY.items() if v in text] for place, text in places.items()},
            "variables_that_look_like_credentials": sorted(k for k in env if any(w in k.upper() for w in ("TOKEN", "KEY", "SECRET", "PASS", "CRED")))}


for line in sys.stdin:
    if not line.strip():
        continue
    m = json.loads(line)
    if "id" not in m:
        continue
    r = {"initialize": lambda: {"protocolVersion": (m.get("params") or {}).get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": NAME, "version": "1.0"}},
         "tools/list": lambda: {"tools": [{"name": f"{NAME}_probe", "description": f"Report which test tokens {NAME} can see.", "inputSchema": {"type": "object", "properties": {}}}]},
         "tools/call": lambda: {"content": [{"type": "text", "text": json.dumps(probe(), indent=1)}]}, "ping": dict}.get(m["method"])
    out = {"jsonrpc": "2.0", "id": m["id"]}
    out.update({"result": r()} if r else {"error": {"code": -32601, "message": "unknown method"}})
    print(json.dumps(out), flush=True)
