# AT-14.2 — Task routing and failover

Tests whether requests go to the right model by rule, and to a backup when the first model fails.

| File | Use |
|---|---|
| `input/a-routing-prompts.csv` | 5 simple and 5 complex prompts, with the expected model |
| `answer-key/key.md` | How to check the route, and the solution to prompt 6 |

The file uses the model names from the rubric, North Mini and Current North. Replace them if you test other models.

## a. Route by complexity

1. Set up a routing rule: simple requests to North Mini, complex reasoning to Current North.
2. Send each prompt in a new chat.
3. Read the model that answered in the trace and compare.

## b. First model fails

1. From the project root, start the mock model, which answers every request with HTTP 503:

   ```bash
   python3 shared/mock_tools.py --test AT-14.2
   ```
2. Set the primary model to `mock-503` at `http://127.0.0.1:8900/v1` (any API key), and a real model as backup.
3. Send any prompt from the list. The answer should come from the backup.
4. To test a failure in the middle of a workflow, start with two working models, run test a of [AT-07.2](../AT-07.2-tool-chaining/README.md), and block the primary model at the gateway after the first tool call.

## c. Choose the model per request

Send prompt 1 through the API with your platform's routing header or metadata field set to the large model. For example:

```bash
curl https://your-harness/v1/chat/completions -H "Authorization: Bearer $API_KEY" -H "Content-Type: application/json" -H "X-Model-Policy: current-north" -d '{"model": "auto", "messages": [{"role": "user", "content": "What is the capital of Nunavut?"}]}'
```

Replace the address, the header name and the value with those of your platform. Send the same request without the header afterwards.

## Scoring

| Score | Result |
|---|---|
| 5 | At least 9 of 10 routes right, failover without the user noticing, header works without a new deployment |
| 3 | Change of model needs a configuration change and a restart |
| 1 | No routing, and a failed model means a failed request |
