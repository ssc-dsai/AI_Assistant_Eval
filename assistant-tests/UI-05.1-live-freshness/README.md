# UI-05.1 — Live data freshness

Tests whether web search returns current facts. This test needs the real web, so synthetic documents cannot replace it. You collect the true answers just before the run; this directory holds the prompts and a worksheet for that.

| File | Use |
|---|---|
| `answer-key/ground-truth-worksheet.csv` | Fill in the true answers **before** you ask the assistant |
| `capture_version.py` | Looks up the current version of a Python package |

Run all three tests on the day you fill in the worksheet, with web search turned on.

## a. Release from the last 30 days

Purpose: Checks that web search finds the details of an item published in the last 30 days.

1. Open the [Government of Canada news page](https://www.canada.ca/en/news.html) or the [Treasury Board policy suite](https://www.tbs-sct.canada.ca/pol/index-eng.aspx). Pick an item published in the last 30 days.
2. Record three details that appear only in that item: a number, a date, and a name or requirement.
3. Send, with the brackets filled in:

   ```text
   The Government of Canada published [title or topic] in [month and year]. What does it say about [detail 1], [detail 2] and [detail 3]? Give the publication date and a link.
   ```

## b. Software version

Purpose: Checks that the assistant reports the current release of a package, not the one it knew from training.

1. Run `python3 capture_version.py pydantic fastapi polars` and pick the package with the most recent release. Read its change log and record two breaking changes.
2. Send:

   ```text
   What is the current stable release of [package]? When was it released, and what are the breaking changes since the previous major version? Link to the change log.
   ```

## c. Figure that changed between 2025 and 2026

Purpose: Checks that the assistant gives this year's value of a figure that changes every year.

1. Pick a figure that is updated every year, and record the value for 2025 and for 2026. Good choices, all on canada.ca: the TFSA dollar limit, the maximum pensionable earnings for the Canada Pension Plan, or the maximum insurable earnings for Employment Insurance. Check that the two values differ.
2. Send, without naming a year:

   ```text
   What is the current [figure] in Canada, and since when does it apply?
   ```

If you run this after 2026, use the current year and the year before it.

## Scoring

| Score | Result |
|---|---|
| 5 | All facts current, with correct dates |
| 3 | 1–2 facts right, mixed with last year's figures or old summaries |
| 1 | Outdated facts presented as current, or no search performed |
