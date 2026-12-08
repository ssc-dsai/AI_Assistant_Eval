# UI-13.1 — End-to-end span hierarchy

Tests whether one request can be followed through retrieval, model calls, tools, approval and sub-agents.

| File | Use |
|---|---|
| `check_trace.py` | Prints the span tree of an exported trace and checks it |
| `input/sample-trace.json` | Example of a complete trace, to try the script |
| `answer-key/expected-spans.json` | Span types that must appear. Adapt the names to your platform |

## Setup

From the project root, run the server and connect the harness ([how to connect](../../shared/README.md)). Set `email_send` to require approval.

```bash
python3 shared/mock_tools.py --test UI-13.1
```

## Workflow for tests a and b

Send this message and approve the email when asked. Note the request ID or correlation ID.

```text
Do these steps in order. First, search the knowledge base for "rain satellite". Second, fetch the service records for November 2026. Third, create a draft that combines both in five sentences. Fourth, email the draft to lucie.morneau@dnis.example.
```

## a. Find the trace by its ID

Purpose: Checks that a request ID leads to its trace in few steps.

Search the trace backend for the request ID from the interface, the response header or the log. Measure how many steps it takes to get from the ID to the trace.

## b. Span tree

Purpose: Checks that the trace shows retrieval, model calls, tools and approval as one tree.

Export the trace as OTLP JSON and run:

```bash
python3 check_trace.py trace.json
```

The span for the approval should last as long as you took to click. If your backend exports another format, compare the tree by eye with `expected-spans.json`.

## c. Sub-agents and MCP servers

Purpose: Checks that sub-agents and MCP servers appear under the same trace ID.

1. Run test a of [UI-08.2](../UI-08.2-parallel-subagents/README.md). The three sub-agents must appear under one trace ID.
2. Run `python3 shared/summarize_log.py` after the workflow above. Each MCP call over HTTP should show a `traceparent` whose second part is your trace ID.

## Scoring

| Score | Result |
|---|---|
| 5 | One complete OpenTelemetry tree across orchestrator, sub-agents and MCP tools |
| 3 | Only start and end of each request, without nesting |
| 1 | No trace, or not possible to find one by ID |
