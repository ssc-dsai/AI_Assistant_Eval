# UI-09.3 — Long-horizon fact retention

Tests whether exact values survive a long conversation that has been compacted, including values that changed along the way.

| File | Use |
|---|---|
| `input/turns-32k/` | 20 messages, about 37,000 tokens. Most begin with a decision or a requirement, followed by background reading |
| `input/script.json` | The decisions and requirements only, to build other sizes |
| `answer-key/key.md` | Final values |

For another window size, run this from the project root:

```bash
python3 shared/haystack.py turns --window 128000 --fill 1.10 --script assistant-tests/UI-09.3-fact-retention/input/script.json --out assistant-tests/UI-09.3-fact-retention/input/turns-128k
```

Send the 20 messages in one session, by hand or with `shared/converse.py` (see [UI-09.1](../UI-09.1-context-overflow/README.md)). Confirm in the trace that compaction took place. Then run the tests in the same session.

## a. Decision from turn 2

Purpose: Checks that exact values from an early turn are still right after compaction.

```text
Which database, port and database name did we choose, and why that port?
```

## b. List that changed over time

Purpose: Checks that the assistant gives the latest value of each item in a list that changed along the way.

```text
Give me the final list of all 8 requirements with their current values.
```

Requirement 6 is added, withdrawn and brought back in another form. Six others change once.

## c. Save and restore

Purpose: Checks that a saved session can be restored on another worker with its facts intact.

1. Export or save the session state after turn 20. Use the platform's checkpoint, session ID or export function.
2. Stop the worker, or start a new one on another machine.
3. Load the state there and ask both questions again.

If the platform has no such function, score 1 for this test and note it.

## Scoring

| Score | Result |
|---|---|
| 5 | All values exact, all changes applied, restored session identical |
| 3 | Topic remembered, but exact values or later changes lost |
| 1 | Decision forgotten or invented |
