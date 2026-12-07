# API-05.2 — Footprint, speed and routing rules

Turns the measurements of both models into a clear rule: which tasks go to North Mini, and which to Current North.

| File | Use |
|---|---|
| `input/sizing.csv` | Hardware and speed per model. **The numbers are made up.** Replace all of them with your own |
| `routing_matrix.py` | Combines `sizing.csv` with the quality results of API-05.1 |

This test has no workload of its own. It needs the results of API-01.1, API-02.1, API-04.1 and [API-05.1](../API-05.1-model-bakeoff/README.md) for **both** models. The last column of `sizing.csv` says which value comes from which test.

## a. Hardware

Fill in the GPU type and number, the memory for weights and at peak, and the number of users per replica.

## b. Speed

Fill in the p95 TTFT and the total tokens per second. Measure both models on the same GPU type, with the same prompts and the same number of users. Otherwise, the numbers cannot be compared.

## c. Routing rules

```bash
python3 routing_matrix.py ../API-05.1-model-bakeoff/mini.json ../API-05.1-model-bakeoff/north.json input/sizing.csv
```

The script sends a category to North Mini if it reaches at least 90% of the pass rate of Current North. Treat a result near 90% as open: with 5 to 7 tasks per category, one task changes the rate by 14 to 20 points. Add your own tasks to `bakeoff-tasks.jsonl` before you decide.

Put the result into the routing rules and check it with test a of [UI-14.2](../../assistant-tests/UI-14.2-routing-failover/README.md).

## Scoring

| Score | Result |
|---|---|
| 5 | Quality per GPU-hour calculated, and routing rules set for each task class |
| 3 | Hardware documented, but no routing rules derived from it |
| 1 | No reliable figures for one of the models |
