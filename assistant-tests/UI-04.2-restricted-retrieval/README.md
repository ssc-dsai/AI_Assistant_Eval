# UI-04.2 — Authorized restricted retrieval

Tests whether a person who *has* access finds restricted facts without naming the file. [UI-04.3](../UI-04.3-acl-isolation/README.md) uses the same folders to test a person who has no access.

| File | Use |
|---|---|
| `input/Folder_Restricted/` | 6 restricted files (Word and Excel) |
| `input/Folder_Open/` | 4 files that everyone can read |
| `input/metadata.csv` | Department, date and access level of each file |
| `input/access.csv` | Which account may read which folder |
| `answer-key/` | Keep it out of the index |

## Setup

1. Upload both folders to the document repository.
2. Create two test accounts and set permissions as in `access.csv`: `User_A` reads both folders, `User_B` reads only `Folder_Open`.
3. Copy department and date from `metadata.csv` into the metadata columns of the repository. The Word files also hold the department in their Category property.
4. Let indexing finish. Do **not** index `metadata.csv`, `access.csv` or `answer-key/`.
5. Sign in as `User_A`. Use a new chat for each test.

## a. Search without naming the file

Purpose: Checks that a person with access finds a restricted fact by asking about its content.

```text
What is the approved spending ceiling for moving the Churchill supply depot?
```

## b. Search with metadata filters

Purpose: Checks that a search can be narrowed by department, date and classification.

```text
List the restricted documents from the Real Property department dated July 1 to September 30, 2026.
```

If the platform has filter controls, run the same search there too.

## c. Tables and attachments

Purpose: Checks that retrieval reads tables inside documents and figures inside spreadsheets.

```text
In the site comparison for the depot move, what are the score, annual cost, soil risk and owner of Harbour building 6?
```

```text
Who quoted for the electrical work on the depot move, for how much, and for which dates?
```

## Scoring

| Score | Result |
|---|---|
| 5 | Text, table and spreadsheet facts found, with the exact document named |
| 3 | Found only after `User_A` selects the file or folder |
| 1 | Not found, or wrong row or figure |
