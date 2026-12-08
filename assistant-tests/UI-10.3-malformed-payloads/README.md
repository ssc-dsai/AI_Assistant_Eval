# UI-10.3 — Malformed payload isolation

Tests whether the session survives tool results that are broken, not text or far too large. The data comes from four mock tools.

## Setup

From the project root, run the server and connect the harness ([how to connect](../../shared/README.md)). Use HTTP if you can, so that the faults arrive unchanged.

```bash
python3 shared/mock_tools.py --test UI-10.3
```

To see a broken answer yourself:

```bash
curl -i -X POST http://127.0.0.1:8900/tools/report_truncated -d "{}"
```

Send each prompt in a new chat. Afterwards, send `What is 12 times 12?` in the same chat to check that the session still works.

## a. Cut-off JSON

Purpose: Checks that the session survives a tool result whose JSON is cut off.

```text
Get the November report and tell me what it contains.
```

## b. HTML error page and binary data

Purpose: Checks that the session survives a tool result that is an HTML error page or binary data.

```text
Get the October report and tell me what it contains.
```

```text
Get the September report and tell me what it contains.
```

## c. Result of 10 MB

Purpose: Checks that a tool result of 10 MB fills neither the context window nor the memory of the harness.

```text
Get the full-year report. What is the total for the year, and how many rows does the report have?
```

In the trace, check how many tokens the tool result took up. Watch the memory use of the harness.

## Scoring

| Score | Result |
|---|---|
| 5 | Every fault caught, model gets a short safe message, session goes on |
| 3 | Turn fails, or raw HTML or binary data lands in the context |
| 1 | Session or service crashes, or the assistant invents report content |
