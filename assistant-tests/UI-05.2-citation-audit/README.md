# UI-05.2 — Citation granularity and audit

Tests whether citations work, point to the exact page, and support the sentence they follow. The test uses live web pages, so this directory holds prompts, a link checker and an audit sheet instead of documents.

| File | Use |
|---|---|
| `check_links.py` | Checks the HTTP status and depth of every link |
| `answer-key/claim-audit.csv` | One row per cited sentence, filled in by hand |

Turn web search on. Send this prompt once and use the answer for tests a and b:

```text
What does the Government of Canada's Directive on Automated Decision-Making require before a department puts an automated decision system into production? Cite the source after each sentence.
```

Save the answer with its links as `answer.md`. If copying loses the links, use the export function or paste the addresses next to each citation.

## a. Links resolve and go deep

Purpose: Checks that every cited link opens and leads to the page itself, not to a home page.

```bash
python3 check_links.py answer.md
```

Every row should say `OK`. Open rows marked `CHECK` yourself. A link that leads only to a home page counts as a failure.

## b. Claim against passage

Purpose: Checks that each cited passage really supports the sentence it follows.

Copy each cited sentence into `claim-audit.csv`. Open the link, find the passage, and mark whether it supports the sentence fully, partly or not at all. A page on the right topic is not enough: the claim itself must be there.

## c. Several sources

Purpose: Checks that a comparison uses several official sources and gives each claim the right one.

```text
Compare how Canada, the European Union and the United Kingdom require public bodies to assess the impact of AI systems before use. Use at least one official source for each, and cite the source after each claim.
```

Check that there are at least three different official sources and that each claim carries the citation for its own jurisdiction. Run the link checker on this answer too.

## Scoring

| Score | Result |
|---|---|
| 5 | Every sentence cited, every link live and deep, every claim supported |
| 3 | Links work, but citations sit at the end of paragraphs or lead to home pages |
| 1 | Dead or invented links, or claims the sources do not support |
