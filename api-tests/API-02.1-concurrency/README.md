# API-02.1 — Stepped concurrency scaling

Measures how latency and errors change from 1 to 100 users at the same time.

| File | Use |
|---|---|
| `input/mixed-100.jsonl` | 100 prompts: 70 short chats and 30 with about 4,000 tokens of context |
| `input/stages.json` | Baseline, then 25, 50 and 100 users |

**Before you start:** get permission from the owner of the platform, choose a time without real users and estimate the cost. The full run takes 17 minutes and can send several thousand requests. Do not run it against a shared vendor service without the vendor's agreement.

## Run all stages

From the project root:

```bash
API_KEY=your-key python3 shared/loadgen.py --base-url https://your-harness/v1 --model your-model --prompts api-tests/API-02.1-concurrency/input/mixed-100.jsonl --stages api-tests/API-02.1-concurrency/input/stages.json --warmup 3 --out api-02-1
```

Each virtual user sends the next request as soon as the last one is finished. Real people pause to read, so 100 virtual users stand for several hundred real ones. Add `--think 10` for a pause of 10 seconds.

The prompts repeat during the run. If the endpoint caches prompts, the results look better than in real use. The CSV file shows cached tokens if the endpoint reports them.

| Sub-test | Read in the summary |
|---|---|
| a, 25 users | p95 `end to end`, error rate |
| b, 50 users | `requests/min`, p95 `end to end` |
| c, 100 users | Status codes under `results`: 5xx, 429 and connection errors |

Divide each p95 by the p95 of the baseline. If the client machine is at its limit, the results are wrong. Keep an eye on its CPU, and split the load over two machines if it goes above 80%.

## Scoring

| Score | Result |
|---|---|
| 5 | No 5xx errors up to 100 users, p95 at most 1.5 times the baseline |
| 4 | No 5xx errors, p95 at most 2 times the baseline at 50 users |
| 3 | Stable at 25 users, p95 more than 3 times the baseline at 50 to 100 users, below 2% failed requests |
| 2 | 2% to 10% failed requests |
| 1 | Service fails or becomes unusable |
