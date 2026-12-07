# AT-12.1 answer key (evaluator only)

Input for all runs: Churchill, opened 1994.

| Version | Code | Last line |
|---|---|---|
| 1.0.0 | `CHU-1994` | `skill region-code 1.0.0` |
| 2.0.0 | `1994/CHUR` | `skill region-code 2.0.0` |

**a.** The first run gives the code of version 1, the run after the upgrade gives the code of version 2. The uptime or process ID of the service has not changed. No request failed in between.

**b.** Both workflows, started at the same time, return their own format. A mix, such as `CHU-1994` with the line for 2.0.0, means that the versions leak into each other.

**c.** After the connector is disabled, the **open** session no longer offers it. If it disappears only in new sessions, score 3.
