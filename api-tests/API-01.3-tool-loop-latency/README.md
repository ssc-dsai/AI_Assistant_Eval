# API-01.3 — Multi-hop tool loop latency

Measures how much time the harness adds between model and tools, and how smoothly text streams.

| File | Use |
|---|---|
| `input/two-hop-prompts.csv` | 5 prompts that each need two tool calls in a row |
| `input/two-hop-25.jsonl` | The same prompts, 5 times each, for the load script |
| `hop_times.py` | Calculates p50 and p95 from the times in your traces |

## Setup

From the project root, run the server and connect the harness ([how to connect](../../shared/README.md)). Both mock tools answer within a few milliseconds, so almost all the time you measure belongs to the model and the harness.

```bash
python3 shared/mock_tools.py --test API-01.3
```

Use the **harness** endpoint. A bare model only asks for the tool and does not run it, so the chain stops after the first step. Turn off approval for both tools.

## Run the workflow 25 times

In a second terminal, from the project root:

```bash
API_KEY=your-key python3 shared/loadgen.py --base-url https://your-harness/v1 --model your-model --prompts api-tests/API-01.3-tool-loop-latency/input/two-hop-25.jsonl --out api-01-3
```

Then check that the 25 runs really made two calls each, 50 in total:

```bash
python3 shared/summarize_log.py
```

## a. Gap before each tool call

For each tool call, read two times in the trace: the end of the model call and the start of the tool call. Enter them in a CSV file as described in `hop_times.py`, with the total time of each run from column `e2e` of `api-01-3.csv`. Then run, from this directory:

```bash
python3 hop_times.py times.csv
```

Without traces, the gap cannot be measured from outside. Mark test a as N/A and note it.

## b. Total time of the two-hop workflow

Read the p95 of `end to end` in the summary of the load script. If the harness has no API that runs tools, send the prompts in the assistant and take the total times from the traces.

## c. Smooth streaming

Use the result of [API-01.1](../API-01.1-chat-latency/README.md) or run the same command again. Read the p99 of `between tokens` in the summary. The column `itl_max` in the CSV file shows the longest pause in each answer; look for values above 2 seconds.

Some endpoints send several tokens at once. The value then describes the chunks and not single tokens. Note it if so.

## Scoring

| Score | Gap per hop (a) | Total p95 (b) | Between tokens p99 (c) |
|---|---|---|---|
| 5 | below 150 ms | below 12 s | below 80 ms |
| 4 | 150 to 500 ms | up to 15 s | up to 150 ms |
| 3 | above 500 ms | 15 to 30 s | occasional stalls |
| 2 | above 1 s | up to 60 s | frequent stalls |
| 1 | above 3 s | above 60 s | pauses of several seconds in most answers |

The rubric sets the values for 3 and 5. The others are suggestions.
