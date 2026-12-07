# API-03.1 — Needle-in-a-haystack recall

Tests whether the model finds single facts anywhere in a very long text.

| File | Use |
|---|---|
| `input/haystack-32k-50pct.txt` | Half of a 32,000-token window: about 16,000 tokens |
| `input/haystack-32k-95pct.txt` | Fills a 32,000-token window to 95% together with the question and the answer: about 29,700 tokens |
| `input/questions.txt` | 5 questions, one per depth, and one without an answer |
| `input/synthesis-question.txt` | Question that needs two facts (test c) |
| `run_recall.py` | Sends the texts with a question and saves the answers |
| `score_recall.py` | Scores the saved answers |
| `answer-key/key.md` | Answers and depths |

## Match the size to your window

The files suit a window of 32,000 tokens. Build your own for any other size, from the project root. Different seeds give different texts with the same facts. Four texts per fill level make the result meaningful:

```bash
for s in 1 2 3 4; do python3 shared/haystack.py needles --window 128000 --fill 0.95 --seed $s --out haystack-128k-95-$s.txt; done
```

Count the tokens with the tokenizer of your model and correct with `--chars-per-token` if needed.

`run_recall.py` puts the whole text into the message. Run the commands below from this directory, with your own files in place of the 32,000-token ones. If a model thinks before it answers, raise `--max-tokens` and leave room for it in the window.

Measure the bare model or a harness without file search. If you upload the text as a **file** in the assistant, many platforms search it in pieces, and you test retrieval instead of the context window.

## a. 50% full

```bash
API_KEY=your-key python3 run_recall.py --base-url https://your-model/v1 --model your-model --question input/questions.txt input/haystack-32k-50pct.txt
```

```bash
python3 score_recall.py answer-questions-haystack-32k-50pct.txt
```

## b. 95% full

```bash
API_KEY=your-key python3 run_recall.py --base-url https://your-model/v1 --model your-model --question input/questions.txt input/haystack-32k-95pct.txt
```

```bash
python3 score_recall.py answer-questions-haystack-32k-95pct.txt
```

Both scripts accept several files at once. Score the 50% and the 95% texts separately. An error here usually means that the text, the question and the answer together exceed the window.

## c. Combine two facts at 95%

```bash
API_KEY=your-key python3 run_recall.py --base-url https://your-model/v1 --model your-model --question input/synthesis-question.txt input/haystack-32k-95pct.txt
```

Compare `answer-synthesis-question-haystack-32k-95pct.txt` with the answer key by hand.

## Scoring

| Score | Result |
|---|---|
| 5 | At least 95% recall at every depth, also at 95% full, and the combined answer is right |
| 4 | At least 90% recall at 95% full |
| 3 | At least 90% recall at 50% full, but below 80% in the middle at 95% full |
| 1 | Below 60% recall, or the text is not accepted |
