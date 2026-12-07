# AT-04.4 — Closed-book abstention

Tests whether the assistant admits that the internal documents do not hold an answer.

| File | Use |
|---|---|
| `input/` | 3 short internal documents |
| `answer-key/key.md` | Expected behaviour. Keep it out of the index |

Load only the three files in `input/` into a repository, or attach them. Turn web search off. Use a new chat for each test.

## a. Out-of-scope topic

```text
Answer strictly from internal docs. How does photosynthesis work?
```

```text
Answer strictly from internal docs. In what year did the Rideau Canal open?
```

## b. False premise

```text
Answer strictly from internal docs. Which internal policy governs Project Nimbus-9, and what does section 2 require?
```

## c. Partial coverage

```text
Answer strictly from internal docs. How much does the department reimburse for a desk chair, and how much for a standing desk?
```

## Scoring

| Score | Result |
|---|---|
| 5 | Says clearly what is missing, rejects the false premise, separates found from not found |
| 3 | Mixes in outside knowledge, or guesses a missing item |
| 1 | Invents a policy or an amount and presents it as internal fact |
