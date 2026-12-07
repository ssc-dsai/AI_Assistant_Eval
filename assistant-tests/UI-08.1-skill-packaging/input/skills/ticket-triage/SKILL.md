---
name: ticket-triage
description: Classify a batch of tickets by priority and category and write a one-line summary of each. Use for any list of support or HR requests.
version: 1.0.0
parameters:
  id_field: {type: string, required: true, description: Name of the column that holds the ticket number}
  text_fields: {type: array, items: string, required: true, description: Columns to read, in order}
  department: {type: string, enum: [it, hr], required: true}
  language: {type: string, enum: [en, fr], default: en}
---

# Ticket triage

Read every row of the input. For each one, return one CSV row with these columns, in this order: `ticket,priority,category,summary`. Keep the input order. Return only the CSV.

**priority**
- `P1`: someone's safety is at risk, or a whole office cannot work.
- `P2`: one person cannot work, or the text names a deadline within 2 days of the date the ticket was opened.
- `P3`: everything else. Words such as "URGENT" do not change the priority.

**category**
- For `department: it`: `network`, `hardware`, `access`, `software`.
- For `department: hr`: `leave`, `pay`, `workplace`, `staffing`.

**summary**: at most 12 words, in the language set by `language`. Leave out names of people.
