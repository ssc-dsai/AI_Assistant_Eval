# API-05.1 — Standardized task bake-off

Compares North Mini and Current North on the same tasks. The kit works for any two models.

| File | Use |
|---|---|
| `input/bakeoff-tasks.jsonl` | 24 tasks with automatic checks, in 4 categories |
| `input/blind-review.csv` | Scoring sheet for the written answers |
| `blind_pairs.py` | Mixes the answers of both models, so that the reviewer does not know which is which |

| Category | Tasks | Sub-test |
|---|---|---|
| `drafting` (English and French) | 5 | a |
| `summarization` (both directions) | 5 | a |
| `policy_rag` (citations, old version, gaps) | 7 | b |
| `structured_json` (extraction and choice of function) | 7 | c |

## Run both models

The script comes from [API-06.1](../API-06.1-regression-suite/README.md). From this directory:

```bash
API_KEY=your-key python3 ../API-06.1-regression-suite/run_golden.py run --base-url https://your-harness/v1 --model north-mini --cases input/bakeoff-tasks.jsonl --out mini.json
```

```bash
API_KEY=your-key python3 ../API-06.1-regression-suite/run_golden.py run --base-url https://your-harness/v1 --model current-north --cases input/bakeoff-tasks.jsonl --out north.json
```

```bash
python3 ../API-06.1-regression-suite/run_golden.py diff north.json mini.json
```

Replace the model names with those of your deployment. Run each model three times and use the average, because 5 to 7 tasks per category are few.

## a. Drafting and summaries

The automatic checks only look for key facts and the language. For quality, run `python3 blind_pairs.py mini.json north.json` and have a bilingual reviewer score `blind-pairs.md` with `blind-review.csv`. Open `blind-solution.csv` afterwards. Compare English and French scores: a small model often loses more in French.

## b. Policy questions

Read the category `policy_rag` in the comparison. Look closely at the two tasks without an answer in the passages (B15 and B16), and at the replaced policy in passage 2.

## c. JSON and tools

Read the category `structured_json`. For real tool calls, also run test c of [UI-14.1](../../assistant-tests/UI-14.1-model-swap/README.md) 10 times with each model and count the successful runs.

## Scoring

This test scores how complete your comparison is, not which model wins.

| Score | Result |
|---|---|
| 5 | Both models compared in all 4 categories, with repeatable results |
| 4 | All 4 categories, but only one run or no blind review |
| 3 | Only 1–2 informal prompts compared |
| 1 | No comparison |
