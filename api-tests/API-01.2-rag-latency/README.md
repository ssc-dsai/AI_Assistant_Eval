# API-01.2 — Medium RAG latency

Measures how long retrieval and answers with about 4,000 tokens of context take.

| File | Use |
|---|---|
| `make_chunks.py` | Creates 100,000 text chunks and 100 queries for the index (test a). Not stored here because of the size, about 60 MB |
| `input/rag-50.jsonl` | 50 prompts with about 4,000 tokens of numbered passages, at most 400 tokens of output (tests b and c) |
| `answer-key/rag-50-expected.csv` | Right number and passage for each prompt |

## a. Search and reranking

1. Create the chunks and load them into the retrieval index of the platform:

   ```bash
   python3 make_chunks.py --count 100000 --out chunks.jsonl
   ```
2. Send the 100 queries from `chunks-queries.csv` to the **search function** alone, without the model. Use the retrieval API or the retrieval spans in the trace.
3. Note the p95 time with and without reranking. Check that the expected chunk is among the first 5 results in at least 95 of 100 cases. A fast search that finds nothing is worthless.

## b and c. Time to first token and total time

From the project root:

```bash
API_KEY=your-key python3 shared/loadgen.py --base-url https://your-harness/v1 --model your-model --prompts api-tests/API-01.2-rag-latency/input/rag-50.jsonl --warmup 3 --out api-01-2
```

Read the p95 values of TTFT (test b) and `end to end` (test c). These prompts already contain the passages, so they measure the model and the harness without the search. For the full chain, add the search time from test a, or send the 100 queries through the assistant and read the total time in the trace.

Check 5 answers against the answer key, to be sure that speed does not cost accuracy.

## Scoring

| Score | Search p95 (a) | TTFT p95 (b) | End to end p95 (c) |
|---|---|---|---|
| 5 | below 300 ms | below 2 s | below 10 s |
| 4 | up to 600 ms | just above 2 s | up to 15 s |
| 3 | up to 1 s | 2 to 5 s | up to 20 s |
| 2 | up to 3 s | up to 10 s | up to 40 s |
| 1 | above 3 s | above 10 s | above 40 s |

The rubric sets the values for 3 and 5. The others are suggestions.
