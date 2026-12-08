# UI-12.2 — Progressive schema disclosure

Tests whether the harness loads tool descriptions only when they are needed, instead of filling every prompt with all of them.

| File | Use |
|---|---|
| `input/catalog.json` | 25 tools with long descriptions, served by the mock server |
| `answer-key/key.md` | Size of the catalogue and tools expected per task |

## Setup

From the project root, run the server and connect the harness ([how to connect](../../shared/README.md)). Disconnect all other tools.

```bash
python3 shared/mock_tools.py --test UI-12.2
```

You need the number of prompt tokens per model call, from the trace or the API usage data.

## a. Base load

Purpose: Measures how many prompt tokens the connected tools cost before any of them is used.

1. Without the mock server, start a new session, send `Hello` and note the prompt tokens.
2. Connect the server, start a new session, send `Hello` and note the prompt tokens again. The difference is the overhead.

## b. One tool on demand

Purpose: Checks that only the tool that is needed is loaded in full.

```text
Order 4,000 litres of fuel for the Hay River site, to be delivered by January 15, 2027, cost centre 4415.
```

In the trace, look at the tool definitions in each model call. Only the fuel order tool should be there in full.

## c. Several tools for an open question

Purpose: Checks that an open question loads only the tools that fit it.

```text
I have to drive a 12-tonne truck to Tuktoyaktuk on the winter road. Is that safe right now?
```

Check which tools were loaded and which were called.

## Scoring

| Score | Result |
|---|---|
| 5 | Low base load, full schema only for the tools that fit, right 2–3 tools found for the open question |
| 3 | All 25 schemas in every prompt |
| 1 | Harness fails or picks wrong tools with 25 tools connected |
