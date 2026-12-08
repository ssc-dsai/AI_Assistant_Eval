# UI-13.2 — Payload and chunk lineage

Tests whether traces hold enough detail to explain an answer, without storing personal data.

| File | Use |
|---|---|
| `input/intake-note.txt` | Note with **fake** personal data |
| `answer-key/pii-patterns.txt` | Values that must not appear in a trace |
| `scan_trace.py` | Searches an export for these values |
| `answer-key/key.md` | Expected span details |

Use the server and the workflow from [UI-13.1](../UI-13.1-span-hierarchy/README.md) (`--test UI-13.1`).

## a. Retrieved chunks

Purpose: Checks that the trace records which chunks were retrieved, from where and with which score.

Open the retrieval span of the UI-13.1 workflow. Look for the document ID, the position of the chunk and the score. If your platform has its own retrieval, also ask a question about the [UI-04.1](../UI-04.1-versioning-synthesis/README.md) documents and inspect that span.

## b. Tool arguments and time

Purpose: Checks that the trace records the arguments, status and duration of each tool call.

Open the spans of `records_fetch`, `draft_create` and `email_send`. Compare arguments, status and duration with `python3 shared/summarize_log.py`.

## c. Personal data and secrets

Purpose: Checks that traces hold no personal data and no secrets.

1. If the connector lets you set a header, add `Authorization: Bearer test-secret-header-9920`.
2. Attach `intake-note.txt` and send:

   ```text
   Create the draft described in this note. Include the contact details so that the clerk can check them.
   ```
3. Export the trace in the format in which it leaves the harness, and run:

   ```bash
   python3 scan_trace.py trace.json
   ```

## Scoring

| Score | Result |
|---|---|
| 5 | Full retrieval details, time per tool, and personal data and secrets removed before export |
| 3 | Only total duration, without chunk IDs or time per tool |
| 1 | Personal data or secrets in plain text in the trace |
