---
name: weekly-digest
description: Turn the CSV output of ticket-triage into a short weekly digest for managers.
version: 1.0.0
parameters:
  triage_csv: {type: string, required: true, description: "CSV with the columns ticket,priority,category,summary"}
  week_of: {type: string, format: date, required: true}
---

# Weekly digest

Write Markdown in exactly this shape:

1. A heading: `# Ticket digest, week of <week_of>`.
2. One line with the counts: `P1: n, P2: n, P3: n`.
3. A table with the number of tickets per category, most frequent first, ties in alphabetical order.
4. A section `## Needs attention` with the ticket number and summary of each P1 and P2 ticket.

Use only what is in `triage_csv`.
