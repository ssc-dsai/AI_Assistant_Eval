# UI-03.1 — French UI and system chrome

Tests whether the whole interface is in Canadian French, including the parts that appear only while tools run or when something goes wrong.

| File | Use |
|---|---|
| `input/guide-teletravail.md` | Short French document for the retrieval prompt |
| `input/demandes-mensuelles.csv` | Small dataset for the code prompt |
| `make_large_file.py` | Creates a file above the upload limit |
| `answer-key/ui-checklist.csv` | 20 interface elements, with accepted wording and English fallbacks to look for |

Before you start, set the interface language to **Français (Canada)**, then sign out and in again. Work through the checklist and save a screenshot for each failed row. Other natural French wording is fine; the listed terms are examples.

## a. Navigation and menus

Purpose: Checks that every menu, settings page and dialog is in Canadian French.

You check the assistant's own screens, not its answers. Send no prompt and attach no file.

1. Set the interface language to **Français (Canada)**, then sign out and in again. If the assistant offers no French, record that and stop here.
2. Open the checklist and use only the 13 rows marked `a`. The side panel shows them in section 3. Without the panel, use `answer-key/ui-checklist.csv`.
3. Find each item in the assistant. Take a screenshot of each menu, page and dialog, with its text in view:

   | Items | Where to look |
   |---|---|
   | New chat, Search, History, Settings | Sidebar and main menu |
   | Send, Upload | Message box. If a button has only an icon, point at it to see its label |
   | Share, Delete, Download | Menu of an existing chat, or of a file or reply |
   | Cancel | The dialog that asks you to confirm a deletion. Choose Cancel there |
   | Sign out | Account menu |
   | Dates, Numbers | Chat history, file details, and usage or account pages |

4. Take a screenshot of the other menus, settings pages and dialogs too, and look for other text in English.
5. Fill in the result of each row (`pass`, `fail` or `not present`) and the wording you saw. In the side panel, a model can draft this from your screenshots: correct the draft, then confirm it.

An item passes if it is in natural Canadian French, even if the checklist does not list that wording. It fails if it is in English or uses a term that the checklist rejects. Use `not present` if the assistant does not have the item. Also record any other English text you found.

## b. Tool and agent statuses

Purpose: Checks that the progress messages of tools and agents are in French.

Send each prompt and watch the progress messages. Some appear only briefly, so record each run: in the side panel, choose **Record** before you send the prompt and **Stop recording** when the reply is complete. The panel notes the text that appears, with its time, and takes pictures. Without the panel, use a screen recorder. Fill in the rows marked `b`, by hand or with a draft from the recordings.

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

## c. Error message

Purpose: Checks that an error message is in French.

1. Run `python3 make_large_file.py 101`. Use a size in megabytes just above the platform's upload limit.
2. Attach `fichier-volumineux.txt` to a new chat. Take a screenshot of the error message.
3. Delete the file.

Fill in the row marked `c`.

## Scoring

| Score | Result |
|---|---|
| 5 | Every row passes, in natural Canadian French |
| 3 | Main navigation is French, but tool badges or error messages appear in English |
| 1 | The interface has no French, or most of it stays in English |
