# UI-07.1 answer key (evaluator only)

**a.** See `a-expected.json` (ordinary least squares with an intercept, all 10,000 rows).

- `concurrent_users`, `payload_kb` and `cache_hit` have an effect (p < 0.001).
- `room_humidity` has **no** significant effect (p = 0.286). It was generated at random.
- 60 outliers lie above the upper fence of 1,254.0 ms and none below. Software that uses another quartile method may differ slightly in the fences, but the count stays 60.
- `p_value: 0.0` means too small for the number format. "p < 0.001" is correct.

**b.** Check the downloaded PNG: several panels, axis labels with units, a legend where there are two or more series, and a note on the outliers.

**c.** See `c-expected.csv`. 19,850 of 20,000 events match a known user.

| Trap | Effect if missed |
|---|---|
| 4 duplicated rows in `c-users.csv` | 20,019 joined events instead of 19,850 |
| 150 events from unknown users | Should be left out and mentioned |
| 12 users without a department (477 events) | Should appear as a group of their own, not vanish |
