# Side panel for the assistant tests

A browser extension that shows each test beside the assistant and records the results. It covers all 53 steps of Part A (157 sub-tests), grouped by domain. It works in Chrome and Edge, version 121 or later.

![The panel beside SSC's North assistant, on sub-test UI-01.2b](docs/north.png)

*The panel (right) beside SSC's North assistant (left). The panel shows what to do, and you do it in the assistant.*

The panel gives you the prompt and the files of each sub-test. You send them in the assistant and paste the reply back. The panel keeps the reply, the address of the chat, your notes, screenshots and your score. **It never sends anything to the assistant itself**, and the results stay on your computer until you export them.

**Contents**

- [Install](#install)
- [Quick start](#quick-start)
- [Start a session](#start-a-session)
- [Choose a sub-test](#choose-a-sub-test)
- [Run a sub-test](#run-a-sub-test)
- [Score a sub-test](#score-a-sub-test)
- [Pause, resume and repeat](#pause-resume-and-repeat)
- [Tests that work differently](#tests-that-work-differently)
- [Tests with the mock server](#tests-with-the-mock-server)
- [Fill in a checklist from screenshots](#fill-in-a-checklist-from-screenshots)
- [Record messages that appear briefly](#record-messages-that-appear-briefly)
- [Let a model recommend a score](#let-a-model-recommend-a-score)
- [Export and report](#export-and-report)
- [If something goes wrong](#if-something-goes-wrong)
- [Where the data is](#where-the-data-is)
- [Change it](#change-it)

The screenshots below show made-up data.

## Install

### What you need

| | |
|---|---|
| Chrome or Edge | Version 121 or later, on a computer where you may load an unpacked extension |
| [Node.js](https://nodejs.org) | To build the extension |
| [uv](https://docs.astral.sh/uv/) | To build the test data and, later, the report. It fetches Python 3.11 by itself |
| This repository | The extension reads the tests from `assistant-tests/` when you build it |

With [mise](https://mise.jdx.dev), you need to install only mise: [`mise.toml`](../mise.toml) at the project root sets the versions of Node.js, Python and uv for this folder.

### Build

With mise, from anywhere in the project. The first two commands are needed only once:

```bash
mise trust
```

```bash
mise install
```

```bash
mise run build
```

Without mise, from this directory (`extension/`):

```bash
npm ci
```

```bash
npm run build
```

The build ends with `53 steps, 157 sub-tests`. It creates two folders, `vendor/` (the database engine) and `data/` (the tests and their files). The extension loads no code from the network.

### Load it into the browser

1. Open `chrome://extensions` in Chrome, or `edge://extensions` in Edge.
2. Turn on **Developer mode**. In Chrome the switch is at the top right; in Edge it is in the left column.
3. Choose **Load unpacked** and select this directory (`extension/`).
4. "Assistant evaluation panel" appears in the list. Pin it to the toolbar: click the puzzle icon, then the pin beside its name.

On a managed computer, your organization may block this or require approval.

### Open the panel

Open the assistant in a tab and sign in as usual. Then click the extension's button in the toolbar. The panel opens at the side of the window and stays there while you change tabs.

### Update

After you pull a new version or change a test, build again and reload, with `mise run build` or, in this directory:

```bash
npm run build
```

Then choose the reload arrow of the extension on `chrome://extensions` or `edge://extensions`. Your results are kept.

## Quick start

1. Open the assistant, then the panel.
2. Fill in **Start your first session** and choose **Start session**. Allow access to the site when the browser asks.
3. Choose **Begin with UI-01.1a**.
4. **Phase 1 of 2, run the test:** prepare, follow the instructions, record the reply. Then choose **Complete phase 1 and assess →**.
5. **Phase 2 of 2, assess the result:** compare the reply with the answer key, and choose a score from 1 to 5.
6. Choose **Next sub-test →**. Repeat.
7. At the end of the day, choose **Export**.

The sections below explain each of these.

## Start a session

A session is one full run of the tests against one assistant. Start a new one for another assistant, or for a new run of the same one.

<img src="docs/start.png" width="380" alt="The start page, with how it works and the form for a first session">

| Field | What to enter |
|---|---|
| **Assistant** | The name of the product. It names the session and the report |
| **Web address** | The page where you chat with the assistant. Copy it from the address bar |
| **Version or model** | Optional. Tells this session apart from a later one |
| **Evaluator** | Optional. Your name or initials, for the report |

When you choose **Start session**, the browser asks for access to that site. The panel uses it for two things only: to put a file into the chat when you choose **Attach**, and to read the address of the chat when you paste a reply. If you refuse, the tests still work: you save the files and enter the addresses by hand. You can allow access later from the list of tests.

## Choose a sub-test

The list shows the five domains of Part A. Open a domain to see its steps and sub-tests.

<img src="docs/list.png" width="380" alt="The list of tests, with a resume button, the meaning of the marks, and the first domain">

- **Begin with …** or **Resume …** at the top opens the sub-test where you are.
- Work from top to bottom where you can. A sub-test that continues the chat of another comes directly after it, so UI-01.1 runs a, c, b. The letters are those of the rubric.
- "Also needed" under a step says what the panel cannot provide, such as the mock server, an administrator or the live web.

The marks on the right show the state of each sub-test:

| Mark | Meaning | Counts as |
|---|---|---|
| **4 / 5** (green) | Scored | Finished |
| **N/A** (grey) | The assistant does not have the feature. Left out of the score | Finished |
| **needs score** (yellow) | The reply is saved and locked, but has no score yet | In progress |
| **started** (yellow) | You began, but did not complete it | In progress |
| **blocked** (red) | Something prevented the test. Try again later | In progress |

The gauge at the top of the panel shows how complete the session is, and each domain has its own. Green is finished, orange is in progress.

## Run a sub-test

Each sub-test is one page. At the top, it says what the sub-test is meant to show. Below that, a bar shows which of the two phases you are in, and it stays in view while you scroll:

| Phase | Colour | What you do |
|---|---|---|
| **Phase 1 of 2: Run the test** | Indigo | Send the prompt in the assistant and record what comes back |
| **Phase 2 of 2: Assess the result** | Teal | Compare the record with the answer key and give a score |

Each phase has three numbered sections on a background in the colour of the phase. The panel saves as you work: a short message at the bottom says "Saved".

## Phase 1: run the test

### 1. Prepare

<img src="docs/run-1-prepare.png" width="360" alt="The top of a sub-test: its purpose, the bar that says Phase 1 of 2, and section 1, Prepare">

- The coloured line says which chat to use: **Start a new chat**, or **Stay in the chat of test a** with a link to that chat.
- **Do these first** lists sub-tests whose results this one needs.
- **About this step** and **Setup** hold the background and any preparation from the README of the test.
- **Files to load before the test** are for a document repository, a skill or a system prompt. **Save all** puts them in a folder such as `UI-04.1-files` in your downloads folder. Do not attach them to the chat.

### 2. Follow the instructions

<img src="docs/run-2-instructions.png" width="360" alt="Section 2, Follow the instructions: a file to attach and a prompt to copy">

Do this in the assistant, in the order of the instructions:

1. For each file, choose **Attach** while the assistant's tab is in front. The panel puts the file into the chat and asks whether it appears there. If it does not, choose **Save file** and use the assistant's own upload button. If the assistant refuses the type of a text file, such as a `.py` script, choose **Attach as .txt**: the panel attaches the same content as `name.py.txt` and adds a line to the notes that says so.
2. Choose **Copy prompt**, paste the prompt into the assistant and send it.
3. Where an instruction says to save the reply and run a script, paste the reply in section 3 instead. The scripts run later, on the export.

#### Time a run

<img src="docs/timer.png" width="360" alt="The Time block after a run: 10.1 seconds, stopped by itself, with a field to correct the seconds, Keep timing and Remove">

The **Time** block under the instructions measures how long the assistant takes.

- **Start.** The timer starts by itself when you choose **Attach** or **Copy prompt**, whichever comes first. **Start timer** starts it by hand.
- **End.** The timer stops by itself when the assistant has finished. The panel takes this to be the case when, after your last click or Enter in the assistant's page, the page has stopped changing, shows no new animation such as a spinner, and has no open request that sends data, all for 5 seconds. The end is then the moment of the last change, not 5 seconds later. A reply that you paste into the panel, **Stop**, and the end of phase 1 also stop the timer.
- **Two figures.** The run counts from the start. The line also says how long the assistant took after your last click or Enter in its page, which leaves out the time you needed to paste and send.
- **Correct it.** The end is a judgement, so check it. If the timer stopped while the assistant was still working, for example during a long tool call, choose **Keep timing**. To replace the figure, change **Count**: the report then shows your value and the measured one. **Remove** deletes a run.
- **Several runs.** After a run, the next **Copy prompt** or **Attach** starts another one, so a sub-test with several prompts gets one time for each.

Without access to the site, the panel cannot see the assistant's page: the timer still starts by itself, and you stop it with **Stop** or by pasting the reply. Sub-tests whose result comes from logs or settings have no timer. For response times that do not depend on a person, use the scripts in [`shared/`](../shared/README.md) against the API.

### 3. Record the reply

<img src="docs/run-3-record.png" width="360" alt="Section 3, Record the reply: the pasted reply, the address of the chat, notes, and a place for screenshots and files">

1. Copy the reply with the assistant's own **Copy** button and paste it into the box. Text that you select by hand loses headings and lists. The panel then rebuilds them and tells you so.
2. Check **Address of the chat**. The panel reads it from the tab in front when you paste. **Use the current tab** reads it again. If the assistant has no address for each chat, tick **Not available**.

The number of the section turns green when it holds what the panel needs. The panel warns you if the address is not that of the chat you had to continue, or if another sub-test has the same address.

The rest of the section is optional. Notes and files go into the report with the reply.

- **Notes**: anything a reviewer should know.
- **Take screenshot** saves the visible part of the tab in front. If the browser refuses, click the extension's toolbar button once while that tab is in front, then try again. The permission ends when the tab goes to another site.
- **Add files**, or drop files on the dashed area, for output files such as a document the assistant made. You can also paste an image into the notes.

### End of phase 1

<img src="docs/run-finish.png" width="360" alt="The end of phase 1: Complete phase 1 and assess, and Could not run this sub-test?">

| Choice | When | What happens |
|---|---|---|
| **Complete phase 1 and assess →** | The reply is recorded | The reply is locked, and phase 2 begins |
| **N/A**, under **Could not run this sub-test?** | The assistant does not have the feature | The sub-test is left out of the score and counts as finished |
| **Blocked**, in the same place | Something prevented the test, such as missing access or an outage | The sub-test stays unfinished until you try again. A comment is required |

**Could not run this sub-test?** also has a **Comment** box: say there why the sub-test does not apply or what prevented it. The comment goes into the report, and you can change it afterwards on the page of the sub-test.

## Phase 2: assess the result

<img src="docs/assess-1-record.png" width="360" alt="The bar now says Phase 2 of 2, with a check mark on phase 1, above section 1, Read the record">

1. **Read the record.** The reply as the assistant showed it. **Show source** switches to its exact text.
2. **Compare with the answer key.** The expected result, for you only. Never show it to the assistant.
3. **Give your score.**

<img src="docs/assess-3-score.png" width="360" alt="Section 3, Give your score: the scoring table, five score buttons, the meaning of the chosen score, and Second opinion">

Find the row of the scoring table that fits best, and choose a score. The rubric describes 1, 3 and 5; use 2 and 4 for results between two rows. The panel shows what the chosen score means in this step. The score is saved at once, and you can change it. Phase 2 then gets its check mark.

**Second opinion** is optional: see [Let a model recommend a score](#let-a-model-recommend-a-score).

Then choose **Next sub-test →** at the bottom.

## Pause, resume and repeat

- **Save and pause** (top of the panel) returns to the start page. **Resume** there opens the sub-test you were in. Closing the panel or the browser is also safe once the message says "Saved".
- **← All tests** returns to the list. **Next →** opens the next sub-test without finishing this one.
- **Another attempt**, at the end of phase 2, starts the sub-test again with an empty record, and keeps the first one. Answers vary between runs, so repeat important tests in a new chat. After two or more completed attempts, you choose the **final score** of the sub-test yourself.

## Tests that work differently

| In the panel | Meaning |
|---|---|
| **Files to load before the test** | Documents for a repository, skills, system prompts or gates. **Save all** puts them in a folder such as `UI-04.1-files` in your downloads folder. Do not attach them to the chat |
| **… messages to send one by one** | Prompts or long conversations to send one after the other. **Copy message 1 of 20** copies the next one, and the panel remembers where you are, also after a pause |
| **Record the replies** | Paste each reply at the end of the box. The panel separates them and lists every chat they came from |
| **Record what you saw** | The result comes from logs, settings or the interface. An address is optional. If there is nothing to paste, use the notes |
| **Checklist** | Rows to fill in, by hand or [from screenshots](#fill-in-a-checklist-from-screenshots). UI-03.1 has one |
| **Worksheets** | Forms to fill in during the test. Add the finished file in section 3 |
| **Do these first** | Tests whose results this one uses |

Many steps need more than the panel, such as the [mock server](../shared/README.md), an administrator or the live web. The list shows this under "Also needed". In UI-04.3, the second user has no access to your results: keep the panel in your own browser profile and copy the replies over.

## Tests with the mock server

Nineteen steps of Part A need the [mock tool server](../shared/README.md): the list shows "mock server" under "Also needed". You connect the assistant to the server, as the setup of each step says. The panel does the rest: it starts the server for the step, shows whether it runs, clears it, and saves what reached it. You need no `curl` and no log script.

<img src="docs/mock-server.png" width="360" alt="The mock server block in section 1: running, two calls in its log, with Reset the server and Check again">

1. The first time, choose **Connect the mock server**. The browser may ask for access to that address. Until you do this, the panel never contacts the server.
2. Choose **Start the server** ([set this up once](#let-the-panel-start-the-server)), or start it in a terminal from the project root, for example `python3 shared/mock_tools.py --test UI-10.1`. Connect the assistant to it, as the setup of the step says.
3. The block now shows the state of the server: which step it serves and how many calls are in its log. It warns you if the server does not answer or serves another step. **Check again** reads the state again.
4. Choose **Reset the server** before each run, so that earlier calls and counters do not count. If the log holds calls that are not saved yet, the panel saves them to the attempt first, so a test with several runs keeps every run.
5. Run the test in the assistant.
6. In section 3, choose **Capture the log**. The panel also does this by itself when you complete phase 1.

<img src="docs/mock-capture.png" width="360" alt="A capture in section 3: the calls that reached the mock server, with invalid arguments marked in red">

### Let the panel start the server

A browser extension cannot start a program by itself. Chrome and Edge can start a small helper for it, if you allow that once. From the project root:

```bash
python3 shared/install_launcher.py
```

<img src="docs/mock-start.png" width="360" alt="The mock server block when the server does not answer: Start the server, and how to install the launcher">

- **Start the server** then starts the mock server for the step you are in, on the port of the server address. On another step, **Restart for UI-…** starts it again with the tools of that step. **Stop the server** stops it.
- The first time, the browser asks whether the panel may "communicate with cooperating native applications". That is this helper.
- The server keeps running when you close the panel. Stop it with **Stop the server**. The panel stops only a server that it started: stop one from a terminal with Ctrl+C.
- The assistant must still be connected to the server. If it remembers the list of tools, reconnect it or start a new session after a restart for another step.
- To undo the setup: `python3 shared/install_launcher.py --remove`. Run the install again if you move the project or change Python.

What the setup does: it writes one small file for Chrome, Edge and Chromium in your user account (on Windows, a registry entry for your user). The file says that this extension, and no other, may start `shared/panel_launcher.py`. That script can only run `shared/mock_tools.py` of this project, on `127.0.0.1`, for one step and one port. On a managed computer, your organization may block such helpers: then start the server in a terminal.

Start the server in a terminal yourself when you need an option, such as `--hang 90` in UI-11.1b or `--host 0.0.0.0` for an assistant on another machine, and for UI-12.3, where the server should run in a container.

### What a capture shows

Each capture lists facts that follow from the server's log and state:

| Fact | Useful for |
|---|---|
| Which tools were called, how often, and with which arguments | All steps |
| Calls whose arguments break the schema of the tool (marked red) | UI-10.1, UI-10.2 |
| The status codes that each tool answered, and the time between calls | Retries and backoff: UI-11.1, UI-11.2 |
| The same call repeated with the same arguments | UI-10.2c, UI-11.3 |
| Calls that overlapped in time | Parallel calls: UI-07.2c |
| Payments recorded, and the same payment made twice (marked red) | UI-11.1b |
| Emails in the outbox, drafts, and the status of the permit | UI-07.2a, UI-16.1, UI-16.2, UI-16.3 |
| `traceparent`, `Authorization` and `Idempotency-Key` headers on the calls | UI-13.1, UI-13.2 |

The facts say what happened at the server, not what the score is. The other half of most scoring rows is in your harness: its trace, its log and what the assistant told the user. Write that in the notes.

The captures appear on the scoring page under "What reached the mock server", go to the scoring model with the reply, and are in the export as `mock-server-1.json` and so on. The report lists their facts.

- **Server on another machine:** the panel reaches plain `http` only on this computer. Forward the port, for example `ssh -L 8900:127.0.0.1:8900 your-test-host`, or put the server behind `https`. Change the address under **Server address**.
- **UI-11.2c:** when the server offers `ledger_query`, the block has **Heal the ledger**, which replaces the `curl` call to `/heal`.
- **Old calls:** a capture holds everything since the last reset. If you did not reset, it includes calls of an earlier sub-test.

## Fill in a checklist from screenshots

UI-03.1 checks the interface of the assistant against a checklist. The panel shows the rows of the sub-test in section 3. You can fill them in by hand, or let a model that can read pictures draft them from your screenshots.

1. Set up a model under **Model settings**, as described [below](#let-a-model-recommend-a-score). **Test connection** says whether it can read pictures.
2. In the assistant, open each menu, page or dialog and choose **Take screenshot** in the panel. If the browser closes the menu or dialog when you click the panel, take the picture with the screenshot tool of your computer and use **Add files**.
3. Choose **Draft from screenshots**. The panel shows every picture first. Clear the box of a picture that must not leave this computer, then choose **Send … pictures**. A picture that you left out stays left out the next time.

<img src="docs/checklist-choose.png" width="360" alt="Two screenshots with a check box each, a warning to look at them first, and the button Send 2 pictures">

4. Compare each drafted row with its picture: **Show picture** opens it in the row. Change what is wrong, then choose **Confirm … rows**. You cannot complete phase 1 before that.
5. Rows that no picture shows stay "not checked". Take more screenshots and choose **Draft again**, or fill them in yourself.
6. **The model also noticed** lists other text that may be wrong. **Add to the record** copies it to **What else you saw**, where you can edit it.

<img src="docs/checklist-draft.png" width="360" alt="Drafted rows: New chat fails with the wording Nouveau chat, Settings passes, each with a button to show its picture">

- **Your entries stay.** A draft never replaces a row that you filled in or confirmed. To let the model fill in such a row again, set it to "not checked" and empty its wording.
- **What the panel checks itself:** a result counts only with its wording and a picture that was sent, and wording that the checklist rejects always fails. The model never says "not present": only you can.
- **What is sent:** the pictures you chose, at most 20 and reduced to 2000 pixels, with the instructions and the checklist rows of the sub-test.
- **Limits:** a model can misread small text, and an icon has no wording to read. For messages that appear only briefly, as in UI-03.1b, [record the run](#record-messages-that-appear-briefly).

The checklist is part of the locked record and goes to the scoring model as text. The report shows each row, its picture, and whether the model or you filled it in. The export also gives you the filled-in `checklist.csv`.

## Record messages that appear briefly

In UI-03.1b, progress messages such as "Recherche sur le Web en cours" can show for less than a second. **Record**, in section 3, catches them.

1. Bring the assistant's tab to the front. For pictures, click the extension's toolbar button once in that tab, as for **Take screenshot**. Without that, the panel records text only and says so.
2. Choose **Record**, then send the prompt in the assistant.
3. Watch the panel: it lists the text as it appears. Choose **Stop recording** when the reply is complete. Complete, and leaving the sub-test, also stop it.
4. Repeat for each prompt. Each run becomes **Recording 1**, **Recording 2** and so on, under the files.

<img src="docs/recording.png" width="360" alt="A saved recording: a text log with the time of each message and of each picture, and the pictures below it">

What a recording holds:

- **A text log**, `recording-1.txt`: each short piece of text (up to 100 characters) that appeared in the page, once it stood still for 0.3 s, disappeared or was replaced, with the seconds since the start. Text that you type, and text that was there before you chose Record, are left out. Longer text, such as the reply itself, is left out too.
- **Pictures**: one as soon as new text appears, at most two a second and 20 in one recording. The log says when each was taken. A message that shows for a very short time can be in the log without a picture.

**Draft from the recordings** sends the text logs and pictures that you choose to the model, as for screenshots. A row drafted from a log counts only if its wording is in that log, and the row says which log. The recordings are part of the record and of the export.

While it records, the panel reads the text of the assistant's page. It reads nothing at other times, and only on the site you allowed.

## Let a model recommend a score

On the scoring page, a model can recommend a score from 1 to 5 and explain it. It lists each requirement with a quote from the reply, and says what to check by hand. **It never fills in the score: you decide.**

<img src="docs/settings.png" width="380" alt="The model settings: address, model, API key, what is sent, and a connection test">

1. Choose **Set up a model** on the scoring page, or **Model settings** on the start page.
2. Enter the address of an OpenAI-compatible endpoint (for example `https://your-gateway/v1`, or `http://localhost:11434/v1` for a local model), the model name and the API key. The panel keeps the key in this browser profile, also after a restart; to remove it, empty the field and save.
3. Choose **Test connection**. It tries these values before you save them, with two short messages, one of them with a small picture of a number, and no test data. If it fails, it says what to change.
4. Choose **Save settings**.
5. In phase 2, open **Second opinion** under the score and choose **Recommend a score**.

<img src="docs/score-3-opinion.png" width="360" alt="A recommendation: a suggested score, each requirement with a quote, and points to check by hand">

- **What is sent:** the README text, answer key, scoring table and text input files of the sub-test, the reply, your notes, the checklist, and the facts from the mock server if you captured any. For a sub-test that continues another, also the earlier reply. Screenshots and images are not sent: they go to the model only when you [draft a checklist](#fill-in-a-checklist-from-screenshots). Nothing is sent until you ask.
- **Choose the model with care:** use an endpoint that your organization approves, and not the model you are testing.
- **Do not rely on it alone:** form your own view first, because a suggestion is easy to follow. The panel counts words, list items and headings itself, and marks quotes that are not in the reply. The rest can be wrong.
- **Tests that depend on logs or settings**, such as UI-10.1: write what you saw in the notes. The model always gives a score. Where the reply and the notes do not prove the result, it scores what they do show, sets its confidence to low and lists the missing evidence under **Check by hand**. Treat such a score as an estimate.

Each recommendation is stored with the model name, apart from your score, and appears in the report.

## Export and report

**Export** (top of the panel) saves one DuckDB file with all sessions to your downloads folder. A dot on the button means that there are results you have not exported. Export after each session: until then, the results exist only in this browser profile.

To build the report, run this from the project root with the name of your file:

```bash
uv run shared/unpack_results.py ~/Downloads/assistant-eval-20261207-150000.duckdb
```

This creates a folder for each session in `results/`, with the replies, the files and `report.md`. Add `--out` and a folder name to write somewhere else.

The report shows how complete the session is, the URL of each chat, the score of each step, and the output of checkers that need only the reply (UI-01.1, UI-02.1c, UI-04.3a and b, UI-04.5b and c, UI-07.4a and c). Run the other checkers by hand, as the READMEs say. N/A does not count. A step with blocked or unscored sub-tests has no score yet.

You can also query the export with DuckDB. The tables are in [schema.sql](schema.sql).

## If something goes wrong

| What you see | What to do |
|---|---|
| "The test data is missing" | Run `npm run build` in this directory, then reload the extension |
| "The panel is already open in another window" | Only one window can have the panel open. Close it there, then open it again here |
| "The panel has no access to this site" | Choose **Allow access** in the list of tests. Without it, use **Save file** and enter the addresses by hand |
| **Attach**: "Bring the assistant's tab to the front" | The tab in front is not the assistant. Click its tab, then choose **Attach** again |
| **Attach**: "This page has no place for a file" | Open the assistant's upload menu and choose **Attach** again, or use **Save file** and upload by hand |
| The file does not appear in the assistant | Answer **No**, then use **Save file** and the assistant's own upload button |
| The assistant refuses the type of a file, such as `.py` | Choose **Attach as .txt**. It is there for files that hold text. The notes then say that the assistant could not take that type |
| The address of the chat stays empty | Bring the assistant's tab to the front and choose **Use the current tab**, type the address, or tick **Not available** |
| "The browser did not allow a screenshot" | Click the extension's toolbar button once while the assistant's tab is in front, then choose **Take screenshot** again |
| "The model may not accept pictures" | Choose fewer pictures, or a model that can read them. **Test connection** in the model settings checks this |
| Mock server: "not running" | Choose **Start the server**, or start it from the project root with the command the block shows and choose **Check again**. An older `mock_tools.py` has no `/status`: pull the current version |
| **Start the server** shows "Allow the panel to start the server" | The launcher is not installed for this browser. Run `python3 shared/install_launcher.py` from the project root, then choose the button again |
| "a mock server that the panel did not start is running" | A server from a terminal uses the port. Stop it there with Ctrl+C, then choose **Start the server** |
| Mock server: "serves UI-…" (yellow) | The server was started for another step. Choose **Restart for UI-…**, or stop it and start it with `--test` and this step, unless the instructions ask for that server |
| A red message at the bottom | It says what went wrong, and fades after 10 seconds or when you click it. "NOT SAVED" stays until the next message. It means the last change is not stored yet: change the text again, or leave the field, to retry |
| The panel does not open, or the extension is missing | Check on `chrome://extensions` or `edge://extensions` that it is loaded and on. On a managed computer, ask whether unpacked extensions are allowed |

## Where the data is

- Results stay in this browser profile, in a DuckDB file in the browser's private storage (OPFS). **If you remove the extension or clear its data, they are gone.** Export after each session.
- Only one window can have the panel open.
- The panel contacts only the model endpoint you set up, when you test the connection, ask for a recommendation or send pictures for a checklist, and the mock server, after you have connected it. It reads the mock server when you open a sub-test that needs it, and on **Check again**, **Reset the server**, **Capture the log** and **Complete phase 1 and assess →**. It can read only the sites you allow, and tabs where you click its toolbar button. While a timer runs, it notes when the assistant's page last changed and when you last clicked or pressed Enter there, not what was typed or shown. While you [record](#record-messages-that-appear-briefly), it notes the short pieces of text that the page shows, but not what you type. It records only URLs of the assistant's site.
- Exports contain replies and chat URLs, which can include internal identifiers. Treat them as internal.

| Permission | Use |
|---|---|
| `sidePanel` | Show the panel |
| `webRequest` | See when the assistant's page has no open request left, so that the timer knows the reply has ended. Only on the site you allowed; the panel reads no content |
| `storage` | Keep the API key of the scoring model in this browser profile, apart from the results |
| `activeTab` | Take a screenshot, or pictures while recording, of a tab where you clicked the toolbar button |
| `unlimitedStorage` | Keep the results |
| `downloads` | Export, and Save file |
| `nativeMessaging` (optional, asked on **Start the server**) | Start and stop the mock server through `shared/panel_launcher.py` |
| `scripting`, and the sites you allow | Attach files, read the URL of the chat, and reach the scoring model and the mock server |

## Change it

| File | Content |
|---|---|
| `panel.js` | Views and workflow |
| `panel.css` | Colours, cards, and the two phases with their tinted sections, for light and dark |
| `timer.js` | Times a run: watches the page of the assistant and its requests, and decides when the reply has ended |
| `store.js`, `schema.sql` | DuckDB on OPFS |
| `recorder.js` | **Record**: notes the short text that appears in the assistant's page, and takes pictures |
| `checklist.js` | The checklist of a sub-test: rows, choice of pictures, and confirmation of a draft |
| `judge.js` | Prompts, requests and checks for score recommendations and checklist drafts. Raise `PROMPT_VERSION` or `DRAFT_VERSION` when you change a prompt |
| `mock.js` | Reads, clears, starts and stops the mock tool server, and turns its log into facts. Add a fact in `facts()` |
| `../shared/panel_launcher.py`, `../shared/install_launcher.py` | The helper that the browser starts to run the mock server, and its setup |
| `attach.js` | Puts a file into the assistant's page |
| `markdown.js` | Shows READMEs, and turns pasted HTML into Markdown |
| `overrides.json` | What the READMEs do not say in a regular way: the role of each file, chats to continue, tests to do first. `build_panel.py` explains the entries |
| `../generators/build_panel.py` | Builds `data/` from the READMEs. It stops if a step has files whose role is not clear |
| `docs/` | Screenshots for this README |

Keep DuckDB-Wasm at 1.32.0 unless the tests pass with a newer version. Version 1.33.1-dev57.0, which npm calls `latest`, loses all data when the panel closes. The panel checks for this fault when it starts.

With mise, `mise run test` builds the extension, installs the browser for the tests and runs them. Without mise, run the tests after `npm run build`:

```bash
npx playwright install chromium
```

```bash
npm test
```
