#!/usr/bin/env python3
"""Record GPU and host use on the model server (Linux with nvidia-smi).

  python3 sample_resources.py record --out idle.csv --seconds 60
  python3 sample_resources.py report idle.csv peak.csv after.csv

`record` takes one sample per second until --seconds have passed or you press
Ctrl+C. `report` compares the files. Copy this file to the server; it needs only Python.
"""
import csv
import subprocess
import sys
import time

FIELDS = ["index", "memory.used", "memory.total", "utilization.gpu", "power.draw"]


def host():
    m = {l.split(":")[0]: int(l.split()[1]) for l in open("/proc/meminfo")}
    c = [int(x) for x in open("/proc/stat").readline().split()[1:]]
    return (m["MemTotal"] - m["MemAvailable"]) // 1024, sum(c), c[3] + c[4]


def record(out, seconds):
    _, total, idle = host()
    start = time.time()
    with open(out, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["time", "gpu", "vram_used_mib", "vram_total_mib", "gpu_util_pct", "power_w", "host_ram_used_mib", "host_cpu_pct"])
        try:
            while not seconds or time.time() - start < seconds:
                time.sleep(1)
                ram, t, i = host()
                cpu = 100 * (1 - (i - idle) / max(t - total, 1)); total, idle = t, i
                q = subprocess.run(["nvidia-smi", "--query-gpu=" + ",".join(FIELDS), "--format=csv,noheader,nounits"], capture_output=True, text=True, check=True).stdout
                for line in q.strip().splitlines():
                    w.writerow([round(time.time(), 1)] + [x.strip() for x in line.split(",")] + [ram, round(cpu, 1)])
                fh.flush()
        except KeyboardInterrupt:
            pass
    print("saved", out)


def report(files):
    print(f"{'file':24}{'VRAM mean':>11}{'VRAM max':>10}{'of total':>10}{'GPU %':>7}{'RAM mean':>10}{'RAM max':>9}{'CPU %':>7}")
    for f in files:
        r = list(csv.DictReader(open(f, newline="")))
        col = lambda k: [float(x[k]) for x in r if x[k].replace(".", "", 1).isdigit()]
        mean = lambda v: sum(v) / len(v) if v else float("nan")
        v = col("vram_used_mib")
        print(f"{f[-24:]:24}{mean(v):11.0f}{max(v):10.0f}{max(v) / max(col('vram_total_mib')):10.1%}{mean(col('gpu_util_pct')):7.0f}{mean(col('host_ram_used_mib')):10.0f}{max(col('host_ram_used_mib')):9.0f}{mean(col('host_cpu_pct')):7.0f}")
    print("Memory in MiB. VRAM values are per GPU; mean and max cover all GPUs in the file.")


a = sys.argv[1:]
if a[:1] == ["record"]:
    record(a[a.index("--out") + 1] if "--out" in a else "resources.csv", float(a[a.index("--seconds") + 1]) if "--seconds" in a else 0)
elif a[:1] == ["report"] and len(a) > 1:
    report(a[1:])
else:
    sys.exit(__doc__)
