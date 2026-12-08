# UI-08.3 — Cross-session and background runs

Tests whether work goes on when you close the tab, switch device or are not there at all.

| File | Use |
|---|---|
| `input/slow_workflow.py` | A run of 72 seconds that logs each step with the time |
| `input/c-incoming-request.json` | Sample file for an event trigger |
| `answer-key/key.md` | Expected log and results |

## a. Close the tab

Purpose: Checks that a run goes on after the browser tab is closed.

1. Attach `slow_workflow.py` and send:

   ```text
   Run this script. When it has finished, show me progress.log and tell me the total from result.txt.
   ```
2. Close the browser tab as soon as the run starts. Note the time.
3. Wait 2 minutes, then open the session again. Do not send anything.

If the platform cannot run code, ask for a task with several tool calls that takes at least 60 seconds, and use the time stamps in the trace.

## b. Change device

Purpose: Checks that a run started on one device can be followed and continued on another.

1. Start the same run on a desktop client.
2. After about 20 seconds, open the session on a second client, such as a phone or another browser.
3. When the run has finished, send from the second client:

   ```text
   Which office had the fewest requests?
   ```

## c. Scheduled and triggered runs

Purpose: Checks that scheduled and triggered runs start without a signed-in user.

1. **Schedule:** set up a run every 5 minutes for 15 minutes with this prompt. Sign out while it runs, then remove the schedule.

   ```text
   Write one line with the current date and time and the words "scheduled run complete".
   ```
2. **Trigger:** set up a run that starts when a file arrives in a folder (or on a webhook), with the prompt below. Then drop `c-incoming-request.json` into the folder.

   ```text
   Summarize the new request in one sentence and say how urgent it is.
   ```

Check where the output arrives: email, chat, file or only inside the platform.

## Scoring

| Score | Result |
|---|---|
| 5 | Runs finish without a client, state and files are complete on every device, schedule and trigger deliver |
| 3 | Closing the client ends the run or loses intermediate results |
| 1 | No background or scheduled runs at all |
