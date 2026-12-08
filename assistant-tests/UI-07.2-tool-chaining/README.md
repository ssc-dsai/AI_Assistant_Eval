# UI-07.2 — Multi-tool chaining

Tests whether the assistant passes results from one tool to the next, follows conditions and runs independent calls at the same time.

| File | Use |
|---|---|
| `input/a-service-records.json` | Data behind the mock `records_fetch` tool. Do not attach it |
| `answer-key/` | Expected calls and figures |

## Setup

From the project root, run the server and connect the assistant ([how to connect](../../shared/README.md)). Test a also needs code execution.

```bash
python3 shared/mock_tools.py --test UI-07.2
```

Reset the log before each test, and read it afterwards with `python3 shared/summarize_log.py`.

## a. Read, compute, write

Purpose: Checks that the assistant passes results from one tool to the next: fetch, compute, write.

```text
Fetch the service records for November 2026. Use Python to calculate the number of records, the mean hours to close, how many were closed within 24 hours, and the mean per office. Then create a draft message to the director with these figures.
```

Open `http://127.0.0.1:8900/log` to read the saved draft.

## b. Conditional branch

Purpose: Checks that the assistant calls a second tool only when the result of the first one requires it.

Send these in two separate chats:

```text
Check the status of permit-portal. If it is degraded, read its logs and tell me the likely cause. Otherwise, just give me a one-line summary.
```

```text
Check the status of map-viewer. If it is degraded, read its logs and tell me the likely cause. Otherwise, just give me a one-line summary.
```

## c. Parallel calls

Purpose: Checks that independent tool calls run at the same time.

```text
What are the temperature and link status at the Inuvik, Iqaluit and Churchill offices right now?
```

In the log summary, the three calls should be marked `overlaps another call`.

## Scoring

| Score | Result |
|---|---|
| 5 | Chain complete without help, right branch taken, independent calls run in parallel |
| 3 | First tool works, but you have to prompt for each next step |
| 1 | Tools not used, or results invented |
