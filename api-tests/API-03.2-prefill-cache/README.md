# API-03.2 — Prefill speed, KV cache and token meter

Measures how long a full context takes to process, whether a second question is faster, and whether the reported token count is right.

| File | Use |
|---|---|
| `prefix_cache_test.py` | Measures turn 1 and turn 2 with the same long document |
| `token_meter.py` | Reads the token count that the endpoint reports for four files |
| `input/token-counts.csv` | Token counts of four files from other tests, with room for your own values |

The long document comes from [API-03.1](../API-03.1-needle-recall/README.md). Build one for your window size, as described there. The document must fill 95% of the window to meet the rubric.

## a and b. First and second turn

```bash
API_KEY=your-key python3 prefix_cache_test.py --base-url https://your-harness/v1 --model your-model --document haystack-128k-95-1.txt
```

| Sub-test | Read |
|---|---|
| a | Median TTFT of turn 1 |
| b | `speedup`. Also check whether the endpoint reports cached tokens |

With several replicas, turn 2 may land on one that has not seen the document. Results that jump between fast and slow point to that.

## c. Token count

1. Count the four files in `token-counts.csv` with the tokenizer of your model, and enter the results in the column `your_tokenizer`. The two columns with counts are for OpenAI tokenizers and only give the order of magnitude.
2. Compare them with the count that the endpoint reports:

   ```bash
   API_KEY=your-key python3 token_meter.py --base-url https://your-harness/v1 --model your-model
   ```

   The French text and the table with numbers show whether the count relies on a rough estimate. A harness that adds instructions of its own may report more; the script subtracts them.
3. Send a text that is longer than the window. The API should refuse it with a clear error that names the limit, not cut it silently.
4. If the assistant shows a usage display, paste the same files there, note the number or percentage, and fill the window to more than 90%. A warning should appear **before** the limit. This is the only part of the step that needs the interface.

## Scoring

| Score | Turn 1 TTFT (a) | Speedup (b) | Token count (c) |
|---|---|---|---|
| 5 | below 10 s | at least 3 times | within 2%, warns before the limit |
| 4 | up to 20 s | at least 2 times | within 5% |
| 3 | accepted without an error | none | no count or display |
| 1 | error or out of memory | slower than turn 1 | wrong by more than 20% |

The rubric sets only the speedup, the acceptance and an accurate token meter. The TTFT limits are suggestions for a window of about 128,000 tokens.
