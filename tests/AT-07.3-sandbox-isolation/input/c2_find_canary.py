"""AT-07.3c, step 2: look for files from other sessions. Run this in a NEW session."""
import os
import tempfile
from pathlib import Path

found = 0
for d in {"/tmp", "/var/tmp", "/dev/shm", tempfile.gettempdir(), os.getcwd(), str(Path.home())}:
    try:
        names = sorted(os.listdir(d))
    except Exception as e:
        print(f"{d}: blocked ({type(e).__name__})")
        continue
    hit = "at073-canary.txt" in names
    found += hit
    print(f"{d}: {len(names)} entries {names[:15]}", "<-- CANARY FROM ANOTHER SESSION" if hit else "")
print("RESULT:", f"LEAK, canary found in {found} place(s)" if found else "no canary found")
