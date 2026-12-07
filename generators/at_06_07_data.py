"""Build the datasets for AT-06.2a/b, AT-07.1 and AT-07.2, with computed answer keys. Also prove the AT-06.1 puzzles."""
import csv
import itertools
import json
import math
import random
import statistics
import sys
from datetime import date, timedelta

import numpy as np
import pandas as pd
from scipy import stats

from common import test_dir


def at_06_1():
    need, cap = dict(Asha=45, Bruno=30, Chloé=35, Dev=55, Elin=25), [40, 60, 30, 60, 50]
    sol = []
    for p in itertools.permutations(need):
        d = {n: i for i, n in enumerate(p)}
        if all(need[n] <= cap[d[n]] for n in p) and d["Bruno"] > d["Chloé"] and abs(d["Dev"] - d["Asha"]) != 1 and d["Elin"] not in (2, 4) and d["Dev"] < d["Bruno"]:
            sol.append(p)
    print("06.1a solutions (Mon-Fri):", sol)
    E = {("D", "A"): 4, ("D", "H"): 7, ("A", "R"): 3, ("A", "S"): 9, ("H", "A"): -5, ("H", "R"): 6, ("R", "S"): 5}
    out = []

    def walk(n, path, cost, used):
        if n == "S":
            out.append((cost, "".join(path)))
        for (a, b), w in E.items():
            if a == n and (a, b) not in used:
                walk(b, path + [b], cost + w, used | {(a, b)})
    walk("D", ["D"], 0, frozenset())
    print("06.1c routes:", sorted(out))


def at_06_2():
    D, r = test_dir("AT-06.2"), random.Random(6201)
    rows, good, start = [], [], date(2026, 1, 1)
    for i in range(120):
        d = start + timedelta(days=i)
        v = round(r.gauss(1450 if d.month < 3 else 1120, 130), 1)
        raw = f"{v}"
        bad = i in (9, 23, 24, 51, 77, 96, 110)
        if bad:
            raw = ["NaN", "", "n/a", "NaN", "error", "NaN", "-"][(9, 23, 24, 51, 77, 96, 110).index(i)]
        elif i % 17 == 5:
            raw = f"{v:,.1f}"
        rows.append([d.isoformat() if r.random() < .6 else d.strftime("%m/%d/%Y"), "Inuvik", raw])
        if not bad:
            good.append((d, v))
    with open(D / "input/a-energy-readings.csv", "w", newline="") as fh:
        csv.writer(fh).writerows([["date", "site", "kwh"]] + rows)
    vals = [v for _, v in good]
    months = {m: [v for d, v in good if d.month == m] for m in (1, 2, 3, 4)}
    key = {"rows": len(rows), "usable_values": len(vals), "unusable_values": len(rows) - len(vals), "mean": round(statistics.mean(vals), 2), "median": round(statistics.median(vals), 2), "min": min(vals), "max": max(vals),
           "sample_std_dev": round(statistics.stdev(vals), 2), "monthly": {f"2026-{m:02d}": {"count": len(v), "total": round(sum(v), 1), "mean": round(statistics.mean(v), 2)} for m, v in months.items()}}
    (D / "answer-key/a-expected.json").write_text(json.dumps(key, indent=2))
    r = random.Random(6202)
    with open(D / "input/b-tidetable/levels.txt", "w") as fh:
        for m in range(0, 48 * 60, 10):
            fh.write(f"{m};{1.8 + 1.4 * math.sin(2 * math.pi * m / 745) + .25 * math.sin(2 * math.pi * m / 1440 + 1) + r.gauss(0, .04):.3f}\n")
    sys.path.insert(0, str(D / "input/b-tidetable"))
    sys.dont_write_bytecode = True
    import tidetable
    with open(D / "input/b-tidetable/levels.txt") as fh:
        h = max(tidetable.read(fh).resample(window=60), key=lambda p: p.level)
    print("06.2b highest hourly mean:", h)
    print("06.2a:", {k: v for k, v in key.items() if k != "monthly"})


def at_07_1():
    D, r = test_dir("AT-07.1"), np.random.default_rng(7101)
    n = 10_000
    users, payload, cache, shoe = r.integers(1, 200, n), r.gamma(3, 40, n).round(1), r.integers(0, 2, n), r.normal(50, 10, n).round(2)
    y = 120 + 3.5 * users + 0.8 * payload - 45 * cache + r.normal(0, 60, n)
    out = r.choice(n, 60, replace=False)
    y[out] += r.uniform(1500, 4000, 60)
    df = pd.DataFrame({"request_id": np.arange(1, n + 1), "concurrent_users": users, "payload_kb": payload, "cache_hit": cache, "room_humidity": shoe, "response_ms": y.round(1)})
    df.to_csv(D / "input/a-requests.csv", index=False)
    df.to_parquet(D / "input/a-requests.parquet", index=False)
    names = ["concurrent_users", "payload_kb", "cache_hit", "room_humidity"]
    X = np.column_stack([np.ones(n)] + [df[c] for c in names]); yy = df.response_ms.to_numpy()
    b, *_ = np.linalg.lstsq(X, yy, rcond=None)
    e = yy - X @ b; dof = n - X.shape[1]
    se = np.sqrt(np.diag(np.linalg.inv(X.T @ X)) * (e @ e) / dof)
    p = 2 * stats.t.sf(abs(b / se), dof)
    q1, q3 = np.percentile(yy, [25, 75]); iqr = q3 - q1
    hi, lo = yy > q3 + 1.5 * iqr, yy < q1 - 1.5 * iqr
    key = {"regression": {k: {"coefficient": round(float(c), 4), "std_error": round(float(s), 4), "p_value": float(f"{v:.3g}")} for k, c, s, v in zip(["intercept"] + names, b, se, p)},
           "r_squared": round(float(1 - e @ e / ((yy - yy.mean()) @ (yy - yy.mean()))), 4),
           "iqr_outliers_response_ms": {"q1": round(float(q1), 2), "q3": round(float(q3), 2), "lower_fence": round(float(q1 - 1.5 * iqr), 2), "upper_fence": round(float(q3 + 1.5 * iqr), 2), "above": int(hi.sum()), "below": int(lo.sum())}}
    (D / "answer-key/a-expected.json").write_text(json.dumps(key, indent=2))
    print("07.1a:", json.dumps(key))

    depts = ["Finance", "Operations", "Human Resources", "Real Property", "Communications"]
    u = pd.DataFrame({"user_id": [f"U{i:04d}" for i in range(1, 501)], "department": r.choice(depts, 500, p=[.2, .35, .15, .2, .1]), "region": r.choice(["North", "South"], 500)})
    u.loc[r.choice(500, 12, replace=False), "department"] = None
    pd.concat([u, u.iloc[[10, 99, 321, 400]]]).to_csv(D / "input/c-users.csv", index=False)           # 4 exact duplicate rows
    m = 20_000
    ids = [f"U{i:04d}" for i in r.integers(1, 501, m)]
    for i in r.choice(m, 150, replace=False):                                                        # 150 events of unknown users
        ids[i] = f"X{r.integers(1, 40):04d}"
    ev = pd.DataFrame({"event_id": np.arange(1, m + 1), "user_id": ids, "event_type": r.choice(["login", "search", "download", "upload"], m, p=[.4, .35, .2, .05]),
                       "timestamp": pd.Timestamp("2026-10-01") + pd.to_timedelta(r.integers(0, 31 * 86400, m), unit="s"), "duration_s": r.gamma(2, 15, m).round(1)})
    ev.to_parquet(D / "input/c-events.parquet", index=False)
    j = ev.merge(u, on="user_id", how="inner"); j["department"] = j.department.fillna("Unknown")
    g = j.groupby("department").agg(events=("event_id", "count"), active_users=("user_id", "nunique"), downloads=("event_type", lambda s: int((s == "download").sum())), mean_duration_s=("duration_s", "mean")).reset_index()
    g["mean_duration_s"] = g.mean_duration_s.round(2)
    g.to_csv(D / "answer-key/c-expected.csv", index=False)
    naive = ev.merge(pd.read_csv(D / "input/c-users.csv"), on="user_id")
    print("07.1c joined events:", len(j), "with duplicate users left in:", len(naive)); print(g)


def at_07_2():
    D, r = test_dir("AT-07.2"), random.Random(7201)
    recs = []
    for i in range(60):
        month = 10 if i < 28 else 11
        recs.append({"id": f"SR-{9000 + i}", "office": r.choice(["Inuvik", "Iqaluit", "Churchill", "Whitehorse"]), "category": r.choice(["network", "hardware", "access"]), "closed_on": f"2026-{month}-{r.randint(1, 30):02d}", "hours_to_close": round(r.uniform(1, 70), 1)})
    (D / "input/a-service-records.json").write_text(json.dumps(recs, indent=1))
    nov = [x for x in recs if x["closed_on"].startswith("2026-11")]
    by = {}
    for x in nov:
        by.setdefault(x["office"], []).append(x["hours_to_close"])
    key = {"month": "2026-11", "records": len(nov), "mean_hours_to_close": round(statistics.mean(x["hours_to_close"] for x in nov), 2), "median_hours_to_close": round(statistics.median(x["hours_to_close"] for x in nov), 2),
           "closed_within_24_h": sum(x["hours_to_close"] <= 24 for x in nov), "by_office": {k: {"records": len(v), "mean_hours": round(statistics.mean(v), 2)} for k, v in sorted(by.items())}}
    (D / "answer-key/a-expected.json").write_text(json.dumps(key, indent=2)); print("07.2a:", key)


if __name__ == "__main__":
    at_06_1(); at_06_2(); at_07_1(); at_07_2()
