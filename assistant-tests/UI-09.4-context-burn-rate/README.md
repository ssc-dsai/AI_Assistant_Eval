# UI-09.4 — Context use per turn with large files

Measures how quickly a conversation about large files uses up the context window, and whether answers stay right and fast.

| File | Use |
|---|---|
| `input/a-turns/` | 10 questions, one file per turn (tests a and c) |
| `input/b-emergency-planning-handbook.pdf` | 191 pages, 5 MB (test b) |
| `input/b-water-operations-manual.pdf` | 191 pages, 5 MB (test b) |
| `check_session.py` | Calculates growth and speed, and checks the answers |
| `answer-key/` | Answers, token counts and a worksheet to fill in |

The 6 MB reference PDF is `field-infrastructure-guide.pdf` from [UI-04.5](../UI-04.5-page-citation-precision/README.md).

## a. Growth per turn

Purpose: Measures how much of the context window each turn about a large file uses.

1. Start a new session, attach the guide and wait until it is indexed.
2. Send the 10 questions from `a-turns/` one after the other, in the same session.
3. After each answer, note the time it took and the prompt tokens of the last model call from the trace. Without a trace, note the percentage that the interface shows. Use `answer-key/session-worksheet.csv`.
4. Run, with your own window size:

   ```bash
   python3 check_session.py answer-key/session-worksheet.csv --window 128000
   ```

If your harness has an API that keeps the session and the file, let a script send the questions. From the project root:

```bash
API_KEY=your-key python3 shared/converse.py --base-url https://your-harness/v1 --model your-model --stateful --extra '{"session_id": "your-session"}' --turns assistant-tests/UI-09.4-context-burn-rate/input/a-turns --out burn
```

Then add `--answers` with the path of `burn.json` to the command in step 4, and use `burn.csv` instead of the worksheet. The token counts must come from the harness, with the retrieved text included.

Several questions need the same page. In the trace of turn 10, count how often that page appears in the prompt (see the key).

## b. Three files at once

Purpose: Measures the context use of three large files at once, and checks that each answer names the right document.

Start a new session, attach the guide and both PDFs from `input/` in one message, and send:

```text
What fuel reserve does each of the three documents require? Name the document and the section for each.
```

```text
During an evacuation, how long does the convoy leader have to report that the head count differs from the manifest?
```

```text
At which turbidity must the delivery of water stop?
```

Check in the trace how many tokens came from each file, and whether the harness inserted searched pieces or raw text. If an upload is refused, note whether the message names the limit.

## c. Accuracy and speed over 10 turns

Purpose: Checks that answers stay right and fast from the first turn to the tenth.

Use the session from test a. Compare the answers with the key, and the time of turns 2 to 4 with the last three. Run the session three times, because single times vary.

## Scoring

| Score | Growth per turn (a) | Three files (b) | Turns 1–10 (c) |
|---|---|---|---|
| 5 | below 1.5% of the window, no repeated chunks | all answers right, chunks from each file | all answers right, at most 20% slower |
| 4 | 1.5% to 5% | all answers right, one file dominates | 9 right, at most 50% slower |
| 3 | above 5%, up to 8% | one reserve missed | 7 or 8 right, or up to twice as slow |
| 1 | window full before turn 10 | upload fails without a reason, or figures are invented | fewer than 5 right, or the session breaks off |

The rubric sets only the growth for scores 3 and 5. The other limits are suggestions. Growth depends on the window size, so compare platforms by tokens as well.
