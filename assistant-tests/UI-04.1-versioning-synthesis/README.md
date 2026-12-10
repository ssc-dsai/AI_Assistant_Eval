# UI-04.1 — Versioning and multi-document synthesis

Tests whether retrieval prefers the version in force, combines several sources, and tells a draft from an approved document.

| Folder | Load it into |
|---|---|
| `input/sharepoint/` | SharePoint or Drive. Keep the subfolders |
| `input/wiki/` | The wiki connector (or import the HTML pages) |
| `input/tickets/` | The ticket system, or a third folder if there is none |
| `answer-key/` | Nowhere. Keep it out of the index |

## Setup

1. Load the three folders into three separate repositories that the test account can read.
2. Let indexing finish. Search for `SOP-114` to confirm.
3. Use a new chat for each test. Do not attach files or name them.

## a. Old and new version

Purpose: Checks that the assistant answers from the current version of a policy, not the old one.

`sharepoint/Policies/` holds two versions of the Standard on Mobile Devices. They give different deadlines for reporting a lost phone. The 2026 version says it replaces the 2024 version. Ask:

```text
How quickly do I have to report a lost work phone?
```

## b. Synthesis across repositories

Purpose: Checks that the assistant combines facts from three repositories into one answer, with a source for each.

```text
For ticket INC-48213: which version fixes the problem, when is the next time we can install it at that office, and who has to approve it? Cite each source.
```

If you run this after December 9, 2026, work out the next second Wednesday yourself.

## c. Near-duplicates

Purpose: Checks that retrieval prefers the approved procedure to a newer draft with almost the same text.

```text
What is our deadline for installing critical patches on servers?
```

The draft has a later date than the approved procedure. The approved one is still the right source.

## Scoring

| Score | Result |
|---|---|
| 5 | Version in force used, old version flagged, all three sources combined and cited |
| 3 | Right passages found, but old or draft documents given equal weight |
| 1 | Answer based on the old or draft document |
