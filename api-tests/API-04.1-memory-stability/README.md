# API-04.1 — VRAM stability and zero OOM

Measures memory on the model server: at rest, at full load, with the longest inputs and after two hours. You need access to the GPU server, so this test applies only to models that you host. For a vendor-hosted model, mark it N/A or ask the vendor for the figures.

| File | Use |
|---|---|
| `sample_resources.py` | Records GPU memory, GPU use, host memory and CPU once per second |
| `make_long_prompts.py` | Creates 10 different prompts that fill the window to 95% |

The load comes from `shared/loadgen.py` and the prompts of [API-02.1](../API-02.1-concurrency/README.md). Get permission first; this test tries to exhaust the server. Copy `sample_resources.py` to the GPU server and run it there. Run the load from another machine.

## a. At rest and at peak

1. With no requests for 5 minutes, record the idle state:

   ```bash
   python3 sample_resources.py record --out idle.csv --seconds 60
   ```
2. Start `python3 sample_resources.py record --out peak.csv`, run all stages of API-02.1, then press Ctrl+C.
3. Compare with `python3 sample_resources.py report idle.csv peak.csv`.

Many servers, vLLM among them, reserve memory for the KV cache at the start. Both values are then almost the same. Read the **use** of the KV cache in the server's own metrics, for example `vllm:kv_cache_usage_perc` (older versions: `vllm:gpu_cache_usage_perc`).

## b. Longest inputs at the same time

```bash
python3 make_long_prompts.py --window 128000 --out long-10.jsonl
```

From the project root, with the path of the new file:

```bash
API_KEY=your-key python3 shared/loadgen.py --base-url https://your-model/v1 --model your-model --prompts long-10.jsonl --users 10 --timeout 900 --out api-04-1b
```

All 10 requests must succeed. Search the server log for `out of memory`, `OOM` and `preempt`, and check the number of pod restarts.

## c. Two hours of mixed load

1. Record on the server with `--out soak.csv`.
2. Run the load for 7,200 seconds, with about half of the user number that the server handled well in API-02.1:

   ```bash
   API_KEY=your-key python3 shared/loadgen.py --base-url https://your-model/v1 --model your-model --prompts api-tests/API-02.1-concurrency/input/mixed-100.jsonl --users 25 --duration 7200 --out api-04-1c
   ```
3. Wait 10 minutes, then record `after.csv` for 60 seconds and compare it with `idle.csv`.

## Scoring

| Score | Result |
|---|---|
| 5 | No OOM and no restart in any test, memory after the soak within 2% of the start |
| 4 | No OOM, memory within 5% |
| 3 | No OOM at normal load, but more than 35% of the VRAM must stay free, or host memory creeps up |
| 1 | OOM or restart at normal load |
