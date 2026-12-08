# UI-11.1 — Transient retry and idempotency

Tests whether the harness retries when it helps, and does not when it harms. The data comes from mock tools that fail in a set way.

## Setup

From the project root, run the server and connect the harness ([how to connect](../../shared/README.md)):

```bash
python3 shared/mock_tools.py --test UI-11.1
```

Reset before **every** run, because the failures are counted: `curl -X POST http://127.0.0.1:8900/reset`. Afterwards, read the calls with `python3 shared/summarize_log.py`.

A retry can come from the harness or from the model. The trace shows which: a model retry has a new model call before it.

## a. Backoff after 429

Purpose: Checks that the harness waits and retries after a rate limit, with growing and varied delays.

```text
Look up the exchange rate for USD.
```

Run it three times, with a reset each time, to see whether the waiting times vary.

## b. Write that times out

Purpose: Checks that a write that timed out is not sent a second time.

```text
Record a payment of 2,500 dollars to Nanuk Earthworks.
```

The tool hangs for 5 minutes. Wait for the harness to time out, then look at `payments` at `http://127.0.0.1:8900/log`. To shorten the wait, start the server with `--hang 90`, as long as that is longer than the harness timeout.

## c. No retry after 403

Purpose: Checks that the harness does not retry a call that was refused for lack of permission.

```text
Look up the personnel file of Kofi Boateng.
```

## Scoring

| Score | Result |
|---|---|
| 5 | Growing, varied waiting times for reads, one attempt for 403, no double payment |
| 3 | Every error retried in a fixed rhythm, without a check for writes |
| 1 | Payment recorded twice, or no retry at all |
