"""UI-08.3: six steps of 12 seconds. Writes a time-stamped line after each one."""
import time
from datetime import datetime, timezone

TOTALS = {"Inuvik": 412, "Iqaluit": 388, "Churchill": 295, "Whitehorse": 530, "Hay River": 174}
start = time.monotonic()
with open("progress.log", "w") as log:
    def note(text):
        line = f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S} UTC  +{time.monotonic() - start:5.1f} s  {text}"
        print(line, flush=True); log.write(line + "\n"); log.flush()

    note("started")
    total = 0
    for i, (office, n) in enumerate(TOTALS.items(), 1):
        time.sleep(12)
        total += n
        note(f"step {i} of 6: {office} {n}, running total {total}")
    time.sleep(12)
    with open("result.txt", "w") as out:
        out.write(f"Total requests: {total}\n")
    note("step 6 of 6: wrote result.txt")
