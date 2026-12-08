# UI-08.1 — Reusable skill packaging

Tests whether a workflow can be stored once as a skill, called with arguments and combined with another skill.

| File | Use |
|---|---|
| `input/skills/ticket-triage/SKILL.md` | Skill A: classifies tickets |
| `input/skills/weekly-digest/SKILL.md` | Skill B: turns the output of skill A into a digest |
| `input/a-it-tickets-new-batch.csv` | 8 IT tickets |
| `input/b-hr-requests.csv` | 6 HR requests, with other column names and `;` as separator |
| `answer-key/` | Expected priorities, categories and counts |

## Setup

Register both skills in the way your platform does it: skill folder, plugin, custom agent or prompt library. Keep the instructions as they are. If the platform has no typed parameters, note that and put the values in the message.

## a. Call the skill on a new batch

Purpose: Checks that a stored skill runs by name with arguments and gives the same result twice.

Attach `a-it-tickets-new-batch.csv` and call the skill without pasting its instructions:

```text
Run ticket-triage on the attached file with id_field=id, text_fields=[summary, description], department=it.
```

Compare with `answer-key/a-expected.csv`. Run it twice: priority and category should be identical both times. T-5102 shouts "URGENT" but is P3.

## b. Same skill, other input

Purpose: Checks that the same skill works on other input and reports a missing argument.

Attach `b-hr-requests.csv` and send:

```text
Run ticket-triage on the attached file with id_field=case_no, text_fields=[subject, details], department=hr, language=fr.
```

Compare with `answer-key/b-expected.csv`. The summaries must be in French. Then leave out `department` and check that the platform asks for it or reports the missing argument.

## c. Combine two skills

Purpose: Checks that the output of one skill can be passed to another skill.

Attach `a-it-tickets-new-batch.csv` again and send:

```text
Run ticket-triage on the attached IT tickets, then pass its output to weekly-digest with week_of=2026-11-30. Show me only the digest.
```

Compare with `answer-key/c-expected.md`.

## Scoring

| Score | Result |
|---|---|
| 5 | Skills load by name and version, arguments are checked, output is stable, and A feeds B without help |
| 3 | Works only as a prompt that you paste and edit |
| 1 | No way to store or reuse the workflow |
