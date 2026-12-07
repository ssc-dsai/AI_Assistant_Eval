# API-01.1 — Interactive chat latency

Measures how quickly short chats start and finish.

| File | Use |
|---|---|
| `input/chat-50.jsonl` | 50 different prompts of about 200 tokens each, with at most 200 tokens of output |

`shared/loadgen.py` sends the prompts to an OpenAI-compatible endpoint and measures the times. Run it from a machine on the same network as the users, and note the region. Measure the **harness** endpoint. For comparison, measure the bare model as well: the difference is the cost of the harness.

## a and b. Time to first token and total time

From the project root:

```bash
API_KEY=your-key python3 shared/loadgen.py --base-url https://your-harness/v1 --model your-model --prompts api-tests/API-01.1-chat-latency/input/chat-50.jsonl --warmup 3 --out api-01-1
```

| Sub-test | Read in the summary |
|---|---|
| a | TTFT, p50 and p95 |
| b | `end to end` p95 and `tokens/s per request` |

If most answers are much shorter than 200 tokens, note it. They make the total time look better.

No API? Use the browser's developer tools: in the Network tab, the time until the first byte of the stream is close to the TTFT. Ten runs are enough for a rough value.

## c. Cold start

1. Send nothing for 15 minutes. Make sure that nobody else uses the deployment.
2. Run the command again without `--warmup`. The first row of the CSV file is the cold start.
3. Repeat it three times and use the median.

To try the script without a real model, run `python3 shared/mock_tools.py` and use `http://127.0.0.1:8900/v1` with the model `mock-ok`.

## Scoring

| Score | TTFT p95 (a) | End to end p95 (b) | Cold start TTFT (c) |
|---|---|---|---|
| 5 | below 0.8 s | below 4 s | below 2 s |
| 4 | up to 1.1 s | up to 6 s | up to 5 s |
| 3 | up to 1.5 s | up to 8 s | above 5 s |
| 2 | up to 3 s | up to 15 s | above 15 s |
| 1 | above 3 s | above 15 s | above 60 s or error |

The rubric sets the values for 3 and 5. The others are suggestions to fill the gaps.
