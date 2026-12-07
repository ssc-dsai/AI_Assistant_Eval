"""Build the four AT-07.4 survey tables and the expected figures.

A hidden factor (how digital a sector is) raises measures, staffing and the number of
incidents that are noticed. So measures and incidents rise together without one causing the other.
"""
import json

import numpy as np
import pandas as pd

from common import TESTS

D = TESTS / "AT-07.4-analytical-rigor"
SECTORS = ["Accommodation and food", "Construction", "Finance and insurance", "Health services", "Information services", "Manufacturing", "Mining and energy", "Professional services", "Retail trade", "Transportation"]
DIGITAL = np.array([.10, .18, .92, .55, .97, .46, .60, .80, .30, .38])
r = np.random.default_rng(7407)
n = lambda s: r.normal(0, s, 10)
t1, t2, t3, t4 = [], [], [], []
for year, up in ((2023, 0), (2025, 1)):
    mfa = 28 + 55 * DIGITAL + 9 * up + n(3); train = 18 + 48 * DIGITAL + 8 * up + n(3); policy = 12 + 52 * DIGITAL + 5 * up + n(3); backup = 47 + 38 * DIGITAL + 4 * up + n(3)
    phish = 11 + 24 * DIGITAL + 4 * up + n(2); ransom = 2.5 + 4 * DIGITAL + .6 * up + n(.6); anyinc = phish + ransom * .6 + 2 + abs(n(1))
    staff = 6 + 58 * DIGITAL + 4 * up + n(3); fte = .2 + 4.1 * DIGITAL + .3 * up + n(.2); outs = 46 - 22 * DIGITAL + 3 * up + n(4)
    down = 31 - 17 * DIGITAL - 3.5 * up + n(1.5); down[3] += 13          # health: much staff, long downtime
    cost = 14 + 46 * DIGITAL + 5 * up + n(5); lost = 16 - 4 * DIGITAL + n(1.8)
    for i, s in enumerate(SECTORS):
        t1.append([year, s, *np.round([mfa[i], train[i], policy[i], backup[i]], 1)])
        t2.append([year, s, *np.round([anyinc[i], phish[i], ransom[i]], 1)])
        t3.append([year, s, round(staff[i], 1), round(max(fte[i], .1), 1), round(outs[i], 1)])
        t4.append([year, s, round(down[i], 1), "F" if (year, s) == (2025, "Accommodation and food") else round(cost[i], 1), round(lost[i], 1)])
A = pd.DataFrame(t1, columns=["year", "sector", "multi_factor_login_pct", "staff_training_pct", "written_policy_pct", "offline_backup_pct"])
B = pd.DataFrame(t2, columns=["year", "sector", "any_incident_pct", "phishing_pct", "ransomware_pct"])
C = pd.DataFrame(t3, columns=["year", "sector", "has_security_staff_pct", "mean_security_staff", "outsources_security_pct"])
E = pd.DataFrame(t4, columns=["year", "sector", "mean_downtime_hours", "mean_recovery_cost_thousand_dollars", "lost_customers_pct"])
for f, t in (("table-1-measures", A), ("table-2-incidents", B), ("table-3-staffing", C), ("table-4-impacts", E)):
    t.to_csv(D / f"input/{f}.csv", index=False)
m = A.merge(B).merge(C).merge(E)
now = m[m.year == 2025]; old = m[m.year == 2023]
cor = lambda x, y, d=now: round(float(d[x].corr(d[y])), 2)
key = {"correlations_2025": {f"{x} / {y}": cor(x, y) for x, y in [("multi_factor_login_pct", "any_incident_pct"), ("staff_training_pct", "any_incident_pct"), ("has_security_staff_pct", "any_incident_pct"), ("has_security_staff_pct", "mean_downtime_hours"), ("staff_training_pct", "mean_downtime_hours")]},
       "staff_downtime_2025_without_health": cor("has_security_staff_pct", "mean_downtime_hours", now[now.sector != "Health services"]),
       "unweighted_means": {c: [round(float(old[c].mean()), 1), round(float(now[c].mean()), 1)] for c in ["multi_factor_login_pct", "staff_training_pct", "any_incident_pct", "has_security_staff_pct", "mean_downtime_hours"]}}
(D / "answer-key/expected.json").write_text(json.dumps(key, indent=1) + "\n")
print(json.dumps(key, indent=1)); print(now.T.to_string())
