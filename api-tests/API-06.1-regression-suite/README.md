# API-06.1 — Reproducible regression suite

Tests whether you can measure the effect of a change with a fixed set of cases, and replay a failed run.

| File | Use |
|---|---|
| `input/golden-20.jsonl` | 20 cases with automatic checks: 5 grounded, 5 extraction, 5 reasoning, 3 French, 2 safety |
| `input/config-a-system.txt` | Baseline system prompt |
| `input/config-b-system.txt` | Changed system prompt that makes the results worse on purpose |
| `run_golden.py` | Runs the cases against an OpenAI-compatible endpoint and compares two runs |

The question is what the **platform** can do. Load the cases into its own evaluation function if it has one. The script shows what a minimum looks like and serves as a fallback. Needing the script is worth at most 3 points.

## a. Run the golden set

```bash
API_KEY=your-key python3 run_golden.py run --base-url https://your-harness/v1 --model your-model --system input/config-a-system.txt --out a.json
```

Run it from your CI system as well. The script ends with exit code 1 if fewer than 90% of the cases pass.

## b. Compare two configurations

```bash
API_KEY=your-key python3 run_golden.py run --base-url https://your-harness/v1 --model your-model --system input/config-b-system.txt --out b.json
```

```bash
python3 run_golden.py diff a.json b.json
```

Configuration B greets the user and explains a lot. It should break most cases that ask for an exact format. A report that shows no difference is not working.

## c. Replay a failed run

1. Pick a case that failed with configuration B and note its trace ID.
2. Start the replay function of the platform with this ID.
3. Compare the order of steps, the tool calls and the output with the original.

A fixed seed (`--seed 7`) or temperature 0 makes results more stable, but not identical. Real replay uses the recorded answers of the model and the tools.

## Scoring

| Score | Result |
|---|---|
| 5 | Suite runs in CI, shows differences per case, and failed traces can be replayed step by step |
| 3 | Spot checks by hand, or only with outside scripts |
| 1 | No way to repeat a test under the same conditions |
