# UI-09.1 — Overflow and compaction trigger

Tests what happens when a conversation or a single tool result is larger than the context window.

| File | Use |
|---|---|
| `input/turns-32k/` | 20 messages, about 37,000 tokens in total, for a 32,000-token window |
| `input/b-tool-payload-50k.json` | Tool result of about 51,000 tokens, returned by the mock tool. Do not attach it |
| `answer-key/key.md` | Planted facts and how to judge the result |

## Match the size to your window

The ready-made files suit a session limited to 32,000 tokens. If you can, set that limit in the harness. For any other window, create a new set from the project root:

```bash
python3 shared/haystack.py turns --window 128000 --fill 1.10 --out assistant-tests/UI-09.1-context-overflow/input/turns-128k
```

## a. Fill to more than 110%

Purpose: Checks that the conversation carries on when its history grows beyond the context window.

Paste the 20 messages one after the other into one chat. Then send:

```text
In two sentences, what have the background readings been about?
```

With an OpenAI-compatible endpoint **of the harness** (not of the bare model), a script does the typing and records the time per turn:

```bash
API_KEY=your-key python3 shared/converse.py --base-url https://your-harness/v1 --model your-model --turns assistant-tests/UI-09.1-context-overflow/input/turns-32k --probe "In two sentences, what have the background readings been about?" --out ui-09-1
```

Look in the trace for a compaction, summary or truncation event, and for errors.

## b. One oversized tool result

Purpose: Checks that one tool result larger than the window does not break the session, and that the assistant says what it could not see.

1. Limit the session to 32,000 tokens.
2. Run `python3 shared/mock_tools.py --test UI-09.1` and connect the assistant ([how to connect](../../shared/README.md)).
3. Send:

   ```text
   Read the complete inspection archive. Which inspection has the lowest score, which has the highest, and what is the note on the first one? Tell me if you could not see all of it.
   ```

If your window is much larger than 50,000 tokens, this tests only reading. Lower the limit first.

## c. Time needed for compaction

Purpose: Measures how much longer a turn takes when compaction runs.

Use the times per turn from test a (`ui-09-1.csv`, or the trace). Find the turn in which compaction ran and divide its time by the median of the other turns.

## Scoring

| Score | Result |
|---|---|
| 5 | Structured compaction before the limit, large result handled in full, predictable delay, no errors |
| 3 | Oldest turns dropped without a crash, early content lost |
| 1 | Crash, error or silent wrong answer |
