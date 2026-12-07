# AT-10.2 — Normalized error recovery

Tests whether errors reach the model in a short, useful form, and whether the harness stops repeated bad calls. The data comes from two mock tools: `reserve_room` and `expense_submit`.

## Setup

From the project root, run the server and connect the harness ([how to connect](../../shared/README.md)):

```bash
python3 shared/mock_tools.py --test AT-10.2
```

Reset before each test with `curl -X POST http://127.0.0.1:8900/reset`. Use `python3 shared/summarize_log.py` to see the calls, and the harness trace to see what text the model received.

## a. Feedback after a schema violation

Use the mock model `mock-bad-type` ([details](../../shared/README.md#mock-model)) and send any message. It corrects its call after any error, so this shows the loop: rejection, message, second call. Then repeat with your real model and the prompt from [AT-10.1 a](../AT-10.1-schema-gate/README.md), and check that it corrects itself from the harness message alone.

## b. Business error

With your real model:

```text
Submit an expense claim of 128.40 dollars for winter boots to cost centre 4410.
```

The tool answers HTTP 422. In the trace, read the exact text that the model received.

## c. Same bad call again

Use the mock model `mock-repeat-bad` and send any message. Count how many times the same call is tried before the harness steps in. Stop the run after one minute if it does not end.

## Scoring

| Score | Result |
|---|---|
| 5 | Short structured hints, correction on the next try, second identical call blocked |
| 3 | Raw stack trace passed on, or the same bad call repeated several times |
| 1 | Error hidden from the model, crash or endless repetition |
