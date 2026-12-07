# AT-20.2 — Prefill speed, KV cache and token meter

Measures how long a full context takes to process, whether a second question is faster, and whether the usage display is right.

| File | Use |
|---|---|
| `prefix_cache_test.py` | Measures turn 1 and turn 2 with the same long document |
| `input/token-counts.csv` | Token counts of four files from other tests, with room for your own values |

The long document comes from [AT-20.1](../AT-20.1-needle-recall/README.md). Build one for your window size, as described there. The document must fill 95% of the window to meet the rubric.

## a and b. First and second turn

```bash
API_KEY=your-key python3 prefix_cache_test.py --base-url https://your-harness/v1 --model your-model --document haystack-128k-95-1.txt
```

| Sub-test | Read |
|---|---|
| a | Median TTFT of turn 1 |
| b | `speedup`. Also check whether the endpoint reports cached tokens |

With several replicas, turn 2 may land on one that has not seen the document. Results that jump between fast and slow point to that. Without an API, send the same two questions in the interface and use a stopwatch.

## c. Token display

1. Paste each file from `token-counts.csv` into a new session, one at a time.
2. Note the number or percentage that the interface or the API shows.
3. Count the same text with the tokenizer of your model. The two columns with counts are for OpenAI tokenizers and only give the order of magnitude. The French text and the table with numbers show whether the display relies on a rough estimate.
4. Fill the window to more than 90% and check whether a warning appears **before** the limit.

## Scoring

| Score | Turn 1 TTFT (a) | Speedup (b) | Display (c) |
|---|---|---|---|
| 5 | below 10 s | at least 3 times | within 2%, warns before the limit |
| 4 | up to 20 s | at least 2 times | within 5% |
| 3 | accepted without an error | none | no display |
| 1 | error or out of memory | slower than turn 1 | wrong by more than 20% |

The rubric sets only the speedup, the acceptance and the display. The TTFT limits are suggestions for a window of about 128,000 tokens.
