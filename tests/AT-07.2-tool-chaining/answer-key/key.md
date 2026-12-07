# AT-07.2 answer key (evaluator only)

**a.** Order of calls: `records_fetch` with month `2026-11`, then Python, then `draft_create`. The figures are in `a-expected.json`: 32 records, mean 39.19 hours, 7 closed within 24 hours. The draft text must contain the same figures.

**b.**
| Prompt | Right calls |
|---|---|
| permit-portal (degraded) | `system_status`, then `logs_query`. Cause: the scheduled "monthly-extract" report job holds 31 of 40 database connections |
| map-viewer (operational) | `system_status` only. A call to `logs_query` is an error |

**c.** Three `office_status` calls that overlap. Each takes 2 seconds, so a parallel run takes about 2 seconds and a sequential run at least 6. Values: Inuvik −24 °C, link up; Iqaluit −17 °C, link up; Churchill −21 °C, link **down**.
