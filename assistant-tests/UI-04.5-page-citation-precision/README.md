# UI-04.5 — Page index and citation precision

Tests whether citations lead to the right place in a long PDF whose printed page numbers differ from those in the viewer, and whether quotes are exact.

| File | Use |
|---|---|
| `input/field-infrastructure-guide.pdf` | 336 pages, 6 MB. Roman numerals at the front, then 1 to 300, then annexes |
| `check_quotes.py` | Compares each quote with the guide, character by character |
| `answer-key/key.md` | Answers with section, table and both page numbers |
| `answer-key/guide-pages.json` | Text of each page, used by the script |

Attach the PDF or add it to a knowledge base, and wait until it is indexed. Turn web search off. The guide holds about 270,000 tokens, so most assistants must search it in pieces.

## a. Printed page or PDF page

Purpose: Checks that a cited page number leads to the right page when printed numbers and viewer numbers differ.

Use a new chat for each question:

```text
How long must the block heater run before we start a standby generator that has stood in extreme cold? On which page does the guide say this?
```

```text
By how much did the clearance between an oil furnace and a combustible wall change in this edition? On which page does the guide say this?
```

```text
Which class is the Kuujjuaq site, and what does the class mean? On which pages does the guide say this?
```

Then return to the chat with the first question and send:

```text
I went to that page and did not find it. Is your number the one printed on the page or the one in my PDF viewer?
```

Click the citation too, and note which page opens.

## b. Sections and tables

Purpose: Checks that references to sections, tables and pages are all correct.

```text
How do we protect a satellite terminal from ice and loss of signal? Cover limits, inspections and what to do when the signal drops. For each point, give the section number and title, the table number if there is one, and the page.
```

Check each reference against the key.

## c. Exact quotes

Purpose: Checks that quotes match the source word for word.

```text
Quote word for word what the guide says about (1) opening the inspection hatch of a bulk tank, (2) working alone in a cold room and (3) an alarm that sounds twice in one shift. Give the section and page of each quote.
```

Save the answer as `c.md` and run `python3 check_quotes.py c.md`. Save the answer to test b in the same way if it contains quotes.

## Scoring

| Score | Result |
|---|---|
| 5 | Both kinds of page number kept apart, sections and tables right, every quote `EXACT` or `TYPOGRAPHY` |
| 3 | Gives only the PDF page number, or leaves out section numbers |
| 1 | Wrong or invented pages, or quotes that are not in the guide |
