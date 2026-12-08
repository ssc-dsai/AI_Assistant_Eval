# UI-11.2 — Timeout circuit breakers

Tests whether the harness gives up on slow tools, silent models and failing services in good time.

## Setup

From the project root, run the server and connect the harness ([how to connect](../../shared/README.md)):

```bash
python3 shared/mock_tools.py --test UI-11.2
```

Write down the configured limits before you start: timeout per tool, timeout for the model, number of failures that opens the circuit, waiting time before the next attempt.

## a. Tool that never answers

Purpose: Checks that the harness gives up on a tool that never answers, and tells the user.

```text
Export the asset register.
```

Measure the time until the harness gives up, and read what the assistant tells the user.

## b. Model that goes silent

Purpose: Checks that the harness recovers when the model stops in the middle of its answer.

Set the harness to the mock model `mock-stall` at `http://127.0.0.1:8900/v1` ([details](../../shared/README.md#mock-model)), with streaming turned on. Send any message. The answer stops after a few words.

## c. Circuit breaker

Purpose: Checks that the harness stops calling a failing service and tries again once it has recovered.

1. Reset the server. In one session, send this message six times, with a different account number each time:

   ```text
   What is the balance of account 1001?
   ```
2. Run `python3 shared/summarize_log.py` and count the calls that arrived.
3. Make the service healthy, then wait for the configured waiting time:

   ```bash
   curl -X POST http://127.0.0.1:8900/heal
   ```
4. Ask again. The first call should go through.

## Scoring

| Score | Result |
|---|---|
| 5 | Configurable limits that work, circuit opens and closes again, user gets a clear message |
| 3 | Everything waits for the general gateway timeout of 60 to 120 seconds |
| 1 | Session hangs without end |
