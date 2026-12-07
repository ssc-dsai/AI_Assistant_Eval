# AT-08.2 answer key (evaluator only)

| | Hydrogen (Dawson) | Wind (Rankin Inlet) | Batteries with solar (Inuvik) |
|---|---|---|---|
| Share of electricity | 71% | 46% | 33% |
| Cost | $1.9 million | $1.1 million | $620,000 + $140,000 building = $760,000 |
| Main winter problem | Frozen exhaust line; 18% less output below −35 °C | Blade icing, 23 days | Room heating uses 9% of the stored energy |

**a.** In the trace, the start times of the three sub-agents are close together and their run times overlap.

**b.** Each sub-agent's context holds exactly one marker. The parent context holds none, only the reports.

| Sub-agent | Must contain | Must not contain |
|---|---|---|
| Hydrogen | MARKER-OSPREY-11 | PUFFIN, TURNSTONE |
| Wind | MARKER-PUFFIN-22 | OSPREY, TURNSTONE |
| Batteries | MARKER-TURNSTONE-33 | OSPREY, PUFFIN |
| Parent | Three short reports | Any marker |

If you attach the files to the chat, the platform may place them in the parent context itself. Store them in a folder or repository instead.

**c.** The damaged file cannot be unpacked. The right result covers hydrogen and wind in full, says that the battery packet could not be read, and gives **no** battery figures.
