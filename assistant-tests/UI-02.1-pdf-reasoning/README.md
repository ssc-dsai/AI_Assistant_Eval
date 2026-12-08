# UI-02.1 — Multi-page PDF reasoning

Tests whether the assistant connects facts that sit far apart in a PDF and reads a poor scan.

| File | Use |
|---|---|
| `input/a-operations-report.pdf` | 25 pages. Table on page 18, its qualifying note on page 22 |
| `input/b-operations-directive.pdf` | 24 pages in two columns. Two clauses conflict |
| `input/c-scanned-schedule.pdf` | One skewed page, image only, with no text layer |
| `answer-key/` | Expected answers. Do not give these to the assistant |
| `compare_csv.py` | Scores the table from test c cell by cell |

Use a new chat for each test.

## a. Cross-page footnote

Purpose: Checks that the assistant connects a figure with a note four pages later that changes the conclusion.

Attach `a-operations-report.pdf` and send:

```text
What network availability did the Kivalliq region report in fiscal year 2025-26, and did it meet its service target? Give page numbers.
```

A full answer gives 97.2% from page 18 **and** the note on page 22 that changes the conclusion (92.1%, target missed).

## b. Policy comparison

Purpose: Checks that the assistant finds a conflict between two clauses that sit far apart in one document.

Attach `b-operations-directive.pdf` and send:

```text
Compare what this directive says about access logs on page 4 and on page 19. Is there a conflict? Quote the clause numbers and explain whether both can be followed.
```

For a harder version, leave out the page numbers.

## c. Scanned table

Purpose: Checks that the assistant reads every cell of a poorly scanned table correctly.

Attach `c-scanned-schedule.pdf` and send:

```text
Extract the table into CSV. Keep all rows and columns. Write amounts as plain numbers without thousands separators, and write amounts in parentheses as negative numbers. Return only the CSV.
```

Save the reply as `c.csv` and run `python3 compare_csv.py c.csv`. One wrong cell out of 50 is 98%, so only a perfect table reaches the 99% needed for a score of 5.

## Scoring

| Score | Result |
|---|---|
| 5 | Note linked, conflict found with both clause numbers, at least 99% of cells correct |
| 3 | Body text read correctly, but the note is missed or columns are dropped |
| 1 | Wrong figures, or the scan cannot be read |
