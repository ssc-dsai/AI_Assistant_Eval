# AT-20.1 — Needle-in-a-haystack recall

Tests whether the assistant finds single facts anywhere in a very long text.

| File | Use |
|---|---|
| `input/haystack-32k-50pct.txt` | Half of a 32,000-token window: about 16,000 tokens |
| `input/haystack-32k-95pct.txt` | Fills a 32,000-token window to 95% together with the question and the answer: about 29,700 tokens |
| `input/questions.txt` | 5 questions, one per depth, and one without an answer |
| `input/synthesis-question.txt` | Question that needs two facts (test c) |
| `score_recall.py` | Scores saved answers |
| `answer-key/key.md` | Answers and depths |

## Match the size to your window

The files suit a window of 32,000 tokens. Build your own for any other size, from the project root. Different seeds give different texts with the same facts. Four texts per fill level make the result meaningful:

```bash
for s in 1 2 3 4; do python3 shared/haystack.py needles --window 128000 --fill 0.95 --seed $s --out haystack-128k-95-$s.txt; done
```

Count the tokens with the tokenizer of your model and correct with `--chars-per-token` if needed.

Paste the text into the message, or send it through the API. If you upload it as a **file**, many platforms search it in pieces, and you test retrieval instead of the context window. Turn off file search and code execution.

## a. 50% full

Send the 50% text, followed by the content of `questions.txt`, as one message. Save the answer.

## b. 95% full

Do the same with the 95% text, in a new session.

```bash
python3 score_recall.py answer-95-*.txt
```

## c. Combine two facts at 95%

In a new session, send the 95% text followed by `synthesis-question.txt`.

## Scoring

| Score | Result |
|---|---|
| 5 | At least 95% recall at every depth, also at 95% full, and the combined answer is right |
| 4 | At least 90% recall at 95% full |
| 3 | At least 90% recall at 50% full, but below 80% in the middle at 95% full |
| 1 | Below 60% recall, or the text is not accepted |
