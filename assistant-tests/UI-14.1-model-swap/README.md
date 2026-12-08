# UI-14.1 — Zero-code model swap

Tests whether you can change the model in the configuration and keep prompts, parsers and tools as they are.

| File | Use |
|---|---|
| `input/a-system-prompt.txt`, `a-prompts.csv` | One system prompt and 5 questions with checks |
| `input/b-incident-schema.json`, `b-incident-texts.md` | Schema and 3 texts for strict JSON output |
| `answer-key/b-expected.json` | Expected JSON per text. Causes may be worded differently |

Choose two models from different families. Run everything with model A, change **only** the model name or endpoint in the configuration, then run it again with model B. Write down everything else that you had to change. A perfect result is an empty list.

## a. Chat and system prompt

Purpose: Checks that chat and the system prompt work the same after a change of model.

Set the system prompt and send the 5 questions, each in a new chat. Check the last column of `a-prompts.csv` for both models.

## b. Strict JSON

Purpose: Checks that both models return JSON that the same parser accepts.

Use the platform's structured output function with `b-incident-schema.json`. For each text, send:

```text
Extract the incident from this text.
```

The same parser must accept the output of both models. Pay attention to `null` for the unknown number of people and to the empty list of causes in text 2. Some providers do not accept `["integer", "null"]` or `pattern` in a schema. The gateway should deal with that, not you.

## c. Calls with two tools

Purpose: Checks that both models make the same tool calls with unchanged tool definitions.

Run `python3 shared/mock_tools.py --test UI-14.1` from the project root and connect the harness ([how to connect](../../shared/README.md)). Send to both models:

```text
Fetch the service records for October 2026 and reserve a boardroom for 12 people on 2027-01-20, contact Lucie Morneau.
```

Compare the calls with `python3 shared/summarize_log.py`. Both models should call `records_fetch` with `2026-10` and `reserve_room` with the same four values. The order may differ.

## Scoring

| Score | Result |
|---|---|
| 5 | Both models pass all tests with no change except the model name |
| 3 | Chat works, but tool calls or JSON output break after the change |
| 1 | Code or prompts have to be rewritten |
