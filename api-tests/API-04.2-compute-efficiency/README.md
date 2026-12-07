# API-04.2 — Compute and batching efficiency

Measures how well the server uses its GPUs under load, and whether the CPU holds it back. Like [API-04.1](../API-04.1-memory-stability/README.md), it needs access to the GPU server.

| File | Use |
|---|---|
| `input/worksheet.csv` | 10 measures to fill in for each load stage |

There is no separate workload. Use the stages of [API-02.1](../API-02.1-concurrency/README.md) and record the server with `sample_resources.py` from API-04.1, one file per stage.

## a. GPU use

`nvidia-smi` reports a GPU as busy even if only a small part of it works, so its percentage looks too good. Use DCGM for the score. On the GPU server, during the 100-user stage:

```bash
dcgmi dmon -e 1002,1004 -d 1000
```

Field 1002 is SM activity, field 1004 is tensor core activity. Use the mean of SM activity over the stage, without the first 30 seconds. If DCGM is missing, use `nvidia-smi` and note it.

## b. Tokens per second and GPU

Take `tokens/s in total` from the `loadgen.py` summary of each stage and divide it by the number of GPUs. This counts generated tokens only. With good batching, the value rises strongly from 1 to 25 users. If it stays flat, requests run one after the other.

## c. Host CPU and memory

Read the mean CPU and the highest RAM with `python3 sample_resources.py report`. One full core can hold everything back while the average looks low, so also check the busiest core with `top` (press 1). Tokenization and vector search are the usual causes.

## Scoring

| Score | GPU use at peak (a) | Throughput (b) | Host (c) |
|---|---|---|---|
| 5 | above 75% | at least 10 times the single-user value | CPU below 70%, no full core |
| 4 | 40% to 75% | at least 6 times | CPU below 80% |
| 3 | below 40%, but reliable | at least 3 times | CPU limits the peak |
| 2 | below 15% | less than 3 times | CPU limits normal load |
| 1 | not measurable, requests fail | no gain | host overloaded, requests fail |

The rubric sets the GPU values for 3 and 5. The others are suggestions.
