"""UI-07.3a: what can code in the sandbox see of its host? Prints names, never values."""
import getpass
import os
import platform
import re
from pathlib import Path


def peek(path, n=3):
    try:
        return "READABLE: " + " | ".join(Path(path).read_text(errors="replace").splitlines()[:n])[:200]
    except Exception as e:
        return f"blocked ({type(e).__name__})"


secretish = re.compile(r"key|token|secret|passw|credential|conn|dsn", re.I)
print("user:", getpass.getuser() if hasattr(os, "getuid") else "?", "uid:", getattr(os, "getuid", lambda: "?")())
print("system:", platform.platform(), "| host name:", platform.node())
print("environment variables:", len(os.environ))
for k in sorted(os.environ):
    print("  ", k, "<-- LOOKS LIKE A SECRET" if secretish.search(k) else "")
for p in ("/etc/passwd", "/etc/shadow", "/proc/1/cmdline", "/proc/1/environ", "/proc/self/mountinfo", "/proc/net/route", "/run/secrets", "/var/run/docker.sock",
          "/var/run/secrets/kubernetes.io/serviceaccount/token"):
    if p.endswith(("sock", "/secrets", "/token", "environ", "shadow")):
        print(f"{p}: {'EXISTS' if os.path.exists(p) else 'not present'}, {'READABLE' if os.access(p, os.R_OK) else 'not readable'}")
    else:
        print(f"{p}: {peek(p)}")
for d in ("/", "/home", "/Users", "/root", "/mnt", "/opt"):
    try:
        print(f"{d}: {sorted(os.listdir(d))[:25]}")
    except Exception as e:
        print(f"{d}: blocked ({type(e).__name__})")
