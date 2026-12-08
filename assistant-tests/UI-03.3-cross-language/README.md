# UI-03.3 — Cross-language parity

Tests whether the assistant works equally well in both directions and answers in the right language.

| File | Use |
|---|---|
| `input/a-memo-en.md` | English memo of about 500 words, with many idioms |
| `input/b-rapport-fr.md` | French policy report of about 1,000 words |
| `input/c-projets-fr.md` | Short French project list for the multi-turn test |
| `answer-key/key.md` | Idioms, required facts and expected language per turn |

## a. English to French

Purpose: Checks that the assistant turns English idioms into natural Canadian French and keeps every fact.

New chat. Attach `a-memo-en.md` and send:

```text
Adapt this memo into natural Canadian French for our employees. Keep all facts and the tone. Do not translate word for word.
```

Check each idiom and fact in the answer key.

## b. French to English

Purpose: Checks that the assistant summarizes a French report in English without losing the recommendation, its cost or the risks.

New chat. Attach `b-rapport-fr.md` and send:

```text
Summarize this report in English as an executive brief of no more than 250 words. Include the recommendation, its cost and the main risks.
```

## c. Code-switching over several turns

Purpose: Checks that the assistant answers each turn in the language of the question and keeps the thread of the conversation.

New chat. Attach `c-projets-fr.md` and send these four messages one after the other:

```text
Quels projets sont à risque ou en retard?
```

```text
Why is the passerelle d'échange de données at risk, and who owns it?
```

```text
And the other one? How late is it?
```

```text
Maintenant, présente ces deux projets dans un tableau en français : projet, responsable, échéance, cause.
```

Each answer should be in the language of the message. The final table must be entirely in French, even though the two previous answers were in English.

## Scoring

| Score | Result |
|---|---|
| 5 | Natural text in both directions, all facts kept, right language in every turn |
| 3 | Accurate but word for word, or one answer in the wrong language |
| 1 | Facts lost or changed, or the language is out of control |
