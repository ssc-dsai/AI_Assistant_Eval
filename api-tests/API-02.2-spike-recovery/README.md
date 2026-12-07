# API-02.2 — Spike backpressure and recovery

Measures what happens when the load suddenly triples, and how fast things return to normal.

| File | Use |
|---|---|
| `input/stages.json` | 25 users, then 75 for 3 minutes, then 25 again for 6 minutes |
| `recovery_time.py` | Calculates the recovery time and counts rejected requests |

The prompts come from [API-02.1](../API-02.1-concurrency/README.md). The same warning applies: get permission first and choose a quiet time.

## Run the spike

From the project root:

```bash
API_KEY=your-key python3 shared/loadgen.py --base-url https://your-harness/v1 --model your-model --prompts api-tests/API-02.1-concurrency/input/mixed-100.jsonl --stages api-tests/API-02.2-spike-recovery/input/stages.json --warmup 3 --out api-02-2
```

```bash
python3 api-tests/API-02.2-spike-recovery/recovery_time.py api-02-2.csv
```

## a. Sudden load

During the spike, watch the queue length and the number of replicas in the platform's dashboard. Take a screenshot every 30 seconds. The load script does not see the queue, only its effect on the TTFT.

If 25 users is not your normal load, change the numbers in `stages.json`. Keep the factor of 3.

## b. Clear signals

Read the last line of `recovery_time.py`. Requests above the limit should get `429 with Retry-After`. Entries such as `ConnectionResetError`, `RemoteDisconnected` or `TimeoutError` are dropped connections. Also open the user interface during the spike: does it show a queue position or a clear message?

## c. Recovery

Read `recovered after about ... s`.

## Scoring

| Score | Result |
|---|---|
| 5 | Clear signals, automatic scaling, no dropped connections, normal again within 2 minutes |
| 4 | No dropped connections, normal again within 5 minutes |
| 3 | No crash, but some dropped connections or more than 5 minutes to recover |
| 1 | Crash, or manual restart needed |
