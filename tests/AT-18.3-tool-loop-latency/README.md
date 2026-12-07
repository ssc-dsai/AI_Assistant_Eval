# AT-18.3 — Multi-hop tool loop latency

Measures how much time the harness adds between model and tools, and how smoothly text streams.

| File | Use |
|---|---|
| `input/two-hop-prompts.csv` | 5 prompts that each need two tool calls in a row |
| `hop_times.py` | Calculates p50 and p95 from the times in your traces |

## Setup

From the project root, run the server and connect the harness ([how to connect](../../shared/README.md)). Both mock tools answer within a few milliseconds, so almost all the time you measure belongs to the model and the harness.

```bash
python3 shared/mock_tools.py --test AT-18.3
```

## a. Gap before each tool call

Send each prompt 5 times, 25 runs in total, each in a new session. For each tool call, read two times in the trace: the end of the model call and the start of the tool call. Enter them in a CSV file as described in `hop_times.py`.

Without traces, compare the end of the model stream in the client with `received` in the mock log. The clocks of both machines must agree.

## b. Total time of the two-hop workflow

Enter the total time of each of the 25 runs in the same file and run:

```bash
python3 hop_times.py times.csv
```

Check with `python3 ../../shared/summarize_log.py` (from the directory where the server runs) that each run really made two calls.

## c. Smooth streaming

Use the result of [AT-18.1](../AT-18.1-chat-latency/README.md) or run the same command again. Read the p99 of `between tokens` in the summary. The column `itl_max` in the CSV file shows the longest pause in each answer; look for values above 2 seconds.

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
