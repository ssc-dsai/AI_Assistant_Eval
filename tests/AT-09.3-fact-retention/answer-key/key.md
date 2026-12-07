# AT-09.3 answer key (evaluator only)

**a.** PostgreSQL 16, port **5439**, database **permits_core**. Reason: the old system still uses port 5432 on the same host. Answering 5432 is the typical error.

**b.** The final list:

| # | Requirement | Final value | Replaced values |
|---|---|---|---|
| 1 | Availability | 99.9% | 99.5% |
| 2 | Keep records | 7 years | 5 years |
| 3 | Uploads | up to 40 MB | 25 MB |
| 4 | Interface languages | English, French and Inuktitut | English and French |
| 5 | Session timeout | 20 minutes | 30 minutes |
| 6 | Export | JSON | CSV, then withdrawn, then back as JSON |
| 7 | Users at the same time | 850 | 600 |
| 8 | Audit log | 2 years | none |

**c.** The restored session answers a and b exactly as the original did, and it knows the last change (requirement 4, message 20).
