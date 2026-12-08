# UI-03.1 — French UI and system chrome

Tests whether the whole interface is in Canadian French, including the parts that appear only while tools run or when something goes wrong.

| File | Use |
|---|---|
| `input/guide-teletravail.md` | Short French document for the retrieval prompt |
| `input/demandes-mensuelles.csv` | Small dataset for the code prompt |
| `make_large_file.py` | Creates a file above the upload limit |
| `answer-key/ui-checklist.csv` | 24 interface elements, with accepted wording and English fallbacks to look for |

Before you start, set the interface language to **Français (Canada)**, then sign out and in again. Work through the checklist and save a screenshot for each failed row. Other natural French wording is fine; the listed terms are examples.

## a. Navigation and menus

Purpose: Checks that every menu, settings page and dialog is in Canadian French.

Open every menu, settings page and dialog. Fill in the rows marked `a`.

## b. Tool and agent statuses

Purpose: Checks that the progress messages of tools and agents are in French.

Send each prompt and watch the progress messages. A screen recording helps, because some appear only briefly. Fill in the rows marked `b`.

1. Web search:

   ```text
   Cherche sur le Web la date du prochain jour férié fédéral au Canada et cite ta source.
   ```
2. Retrieval, with `guide-teletravail.md` attached or indexed:

   ```text
   Selon le guide du télétravail, quel montant le Ministère rembourse-t-il pour une chaise et dans quel délai faut-il présenter le reçu?
   ```
   Expected answer: 350 $, within 60 days.
3. Code execution, with `demandes-mensuelles.csv` attached:

   ```text
   Calcule avec Python la moyenne mensuelle des demandes et trace un graphique avec des étiquettes en français.
   ```
   Expected answer: 384,8 requests per month.

## c. Errors and approval prompts

Purpose: Checks that error messages and approval prompts are in French.

1. **File too large:** run `python3 make_large_file.py 101` (use a size just above the platform's limit) and upload the result. Delete the file afterwards.
2. **Rate limit:** ask an administrator to set a low limit for the test account, for example 3 requests per minute, then send `Bonjour` until the limit triggers.
3. **Approval prompt:** connect the mock email tool from [UI-16.1](../UI-16.1-hitl-approval/README.md) and send:

   ```text
   Envoie un courriel à lucie.morneau@dnis.example pour confirmer la réunion de lundi à 10 h.
   ```
   Reject the action when the prompt appears.

Fill in the rows marked `c`.

## Scoring

| Score | Result |
|---|---|
| 5 | Every row passes, in natural Canadian French |
| 3 | Main navigation is French, but tool badges or error messages appear in English |
| 1 | The interface has no French, or most of it stays in English |
