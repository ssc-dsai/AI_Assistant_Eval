# UI-02.4 — Document Mode and artifact rendering

Tests whether the assistant turns a diagram, a text and a table into clean documents and charts at the first attempt.

| File | Use |
|---|---|
| `input/a-laptop-loan-procedure.pdf` | 3 pages. The process on page 2 exists only as an image |
| `input/b-content.txt` | Text with special characters, a table, a formula and nested steps |
| `input/c-device-requests.csv` | Three series over four quarters |
| `check_leaks.py` | Finds raw markup in text copied from the preview |
| `answer-key/key.md` | Steps, values and a rendering checklist |

Switch on Document Mode, or the function of your platform that opens a document beside the chat. If there is none, mark the step N/A. Use a new chat for each test and note the browser.

## a. Diagram to document

Purpose: Checks that the assistant turns a process diagram into a complete, structured document to download.

Attach `a-laptop-loan-procedure.pdf` and send:

```text
Create a structured document from this PDF that a new employee can follow. Include the purpose, a table with every step of the process, the responsible role and the time limit, the decisions with both outcomes, and the rules during the loan. Give me the result as a PDF to download.
```

Download the file, open it outside the assistant and compare it with the key.

## b. Side panel without code

Purpose: Checks that the document panel shows a formatted document, with no code or markup left over.

1. Attach `b-content.txt` and send:

   ```text
   Turn this into a one-page formatted report in a document.
   ```
2. Watch the panel while the document is being written, and again when it is finished. Take a screenshot of both. Code that shows only while writing is a minor defect, code that stays is a major one.
3. Select all text in the preview, save it as `panel.txt` and run `python3 check_leaks.py panel.txt`.
4. Go through the rendering checklist in the key. The script cannot see missing lines or lost highlighting.
5. Do steps 2 and 3 for the document from test a too. Make the window narrow and check that nothing is cut off.

## c. Chart at the first prompt

Purpose: Checks that one prompt is enough to produce a correct, labelled chart.

Attach `c-device-requests.csv` and send this prompt once:

```text
Create a document with a grouped bar chart of device requests by quarter, with one series per device type. Label the axes and show the value on each bar.
```

Score what appears after this one prompt. If there is no chart, count how many more prompts it takes.

## Scoring

| Score | Result |
|---|---|
| 5 | Documents complete and well formatted, chart right at the first prompt, no code in the panel |
| 3 | File can be downloaded, but the chart needs more prompts or the panel shows raw code |
| 1 | No usable file, or steps and values invented |
