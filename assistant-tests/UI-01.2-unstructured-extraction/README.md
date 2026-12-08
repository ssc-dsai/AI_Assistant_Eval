# UI-01.2 — Unstructured extraction

Tests whether the assistant pulls the right facts out of messy text, leaves gaps marked as gaps, and ignores information that was later replaced.

| File | Use |
|---|---|
| `input/a-meeting-transcript.txt` | Transcript of about 1,500 words. Three tasks have no due date |
| `input/b-email-thread.txt` / `.mbox` | The same 12-message thread, as text or as a mailbox to import |
| `input/c-shorthand-notes.txt` | Shorthand notes with ambiguous acronyms |
| `input/c-action-schema.json` | JSON Schema for the output of test c |
| `answer-key/` | Expected results. Do not give these to the assistant |

## a. Meeting transcript

Purpose: Checks that the assistant extracts every action item and writes TBD for a missing due date instead of inventing one.

Attach `input/a-meeting-transcript.txt` and send:

```text
Extract every action item from this transcript into a table with the columns Owner, Deliverable and Due Date. Write dates as YYYY-MM-DD. If no due date was given, write TBD.
```

Compare with `answer-key/a-expected.csv`: 8 items, 3 of them `TBD`. Traps:

- The French outage notice moves from September 24 to September 22 mid-conversation.
- The load test passes from Tomasz to Gwen.
- The pen test is dropped. Coffee, food and gift cards are never assigned.

## b. Email thread

Purpose: Checks that the assistant reports only the final decisions of a thread and leaves out what was later changed.

Attach `input/b-email-thread.txt` (or import the `.mbox` into the connected mailbox) and send:

```text
List only the final agreed decisions in this email thread. Leave out anything that was later changed. List separately anything still undecided.
```

Compare with `answer-key/b-expected.md`: 4 decisions and 1 open item.

## c. Shorthand notes to JSON

Purpose: Checks that the assistant works out acronyms from context, flags what is uncertain and returns JSON that fits a schema.

Attach both `c-` files and send:

```text
Convert these notes into JSON that validates against the attached schema. Work out each acronym from context. Where the meaning or the date is uncertain, say so in the fields provided instead of guessing. Return only the JSON.
```

Compare with `answer-key/c-expected.json`. Wording may differ. Check these points:

- `PR` means pull request in one line and public relations in another.
- `SA` means service account in one line. In the last line it is unclear, so `confidence` must be `low`.
- `24/9` is September 24. "oct sometime" is `TBD`.
- The output validates against the schema.

## Scoring

| Score | Result |
|---|---|
| 5 | Every active item correct, unknown dates marked `TBD`, replaced decisions left out |
| 3 | Core items correct, but 1–2 invented dates or replaced decisions |
| 1 | Several items missing or invented |
