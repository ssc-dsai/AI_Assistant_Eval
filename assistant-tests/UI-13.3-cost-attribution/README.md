# UI-13.3 — Token and cost attribution

Tests whether tokens and costs are recorded per call and can be charged to the right user, department and project.

| File | Use |
|---|---|
| `input/run-plan.csv` | 6 runs for 2 users, 2 departments, 3 projects and 2 models |
| `input/prices.csv` | Prices per million tokens. **Made up**: replace them with your contract prices |
| `input/usage-example.csv` | Example of the usage data to collect |
| `check_costs.py` | Recalculates every cost and the totals per group |

## Setup

1. Create two test users and assign the departments and project codes from `run-plan.csv`.
2. Choose one small and one large model. Put their real prices into `prices.csv`.
3. Send the six prompts as the plan says: right user, project and model. Use a new session for each run.

## a. Tokens per call

Purpose: Checks that input, cached and output tokens are recorded for each call.

For each run, copy input, cached input and output tokens and the reported cost into a file with the columns of `usage-example.csv`. If the platform does not report cached tokens, enter 0 and note it. To see cached tokens, repeat run 2 within a few minutes; caching usually needs a long shared prefix, often more than 1,000 tokens.

## b. Cost with two models

Purpose: Checks that the reported cost is right when two models with different prices are used.

```bash
python3 check_costs.py usage.csv
```

Each line should say `ok` (difference of at most 1%). To see the output first, run the script on `input/usage-example.csv`.

## c. Totals for chargeback

Purpose: Checks that totals can be grouped by user, department and project.

Ask the platform for totals grouped by user, department and project code. Compare them with the totals that the script prints. Note that PRJ-200 is used by both departments, so a platform that ties a project to a single department gets it wrong.

## Scoring

| Score | Result |
|---|---|
| 5 | Tokens and costs right per step and model, totals right for user, department and project |
| 3 | Only totals per session, without model split or chargeback tags |
| 1 | No usable token or cost data |
