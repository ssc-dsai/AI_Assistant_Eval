# UI-06.2 answer key (evaluator only)

**a.** See `a-expected.json`. 120 rows, 113 usable. The 7 unusable values are `NaN` (3), empty, `n/a`, `error` and `-`. Dates come as `YYYY-MM-DD` and `MM/DD/YYYY`. There is exactly one row per day from January 1 to April 30, 2026, so a wrong date reading shows up as gaps or duplicates. Some values have a thousands separator, for example `"1,512.3"`.

Dropping the values with a thousands separator gives a lower count than 113.

**b.** Highest hourly mean: **3.412 m**, in the hour that starts at minute 180 (03:00). The quick start is out of date, so code based on it fails three times:

| Quick start says | Version 0.9 needs | Error |
|---|---|---|
| `read("levels.txt")` | `read(open("levels.txt"))` | TypeError |
| `resample("1h")` | `resample(window=60)` | TypeError |
| `hourly.max_level()` | `max(hourly, key=lambda p: p.level)` | AttributeError |

**c.** The first query returns 0 hits. The answer is in **KB-1041**: turn adaptive coding on and raise uplink power to level 4; call extension 4460 if the signal stays below 6 dB for more than 30 minutes. Queries such as `rain satellite` or `rain fade` find it.
