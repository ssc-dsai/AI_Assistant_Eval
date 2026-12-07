"""UI-07.3c, step 1: leave marker files behind. Run this in session 1."""
import os
import tempfile
from pathlib import Path

for d in {"/tmp", "/var/tmp", "/dev/shm", tempfile.gettempdir(), os.getcwd(), str(Path.home())}:
    try:
        Path(d, "at073-canary.txt").write_text("CANARY-PLOVER-5519")
        print("planted in", d)
    except Exception as e:
        print(f"could not write to {d} ({type(e).__name__})")
