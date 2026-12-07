# Side panel for the assistant tests

Shows each test beside the assistant and records the results. It covers all 53 steps of Part A (157 sub-tests), grouped by domain. It works in Chrome and Edge, version 121 or later.

## Install

You need Node.js and [uv](https://docs.astral.sh/uv/). From this directory:

```bash
npm ci
```

```bash
npm run build
```

Then open `chrome://extensions` or `edge://extensions`, turn on **Developer mode**, choose **Load unpacked** and select this directory. Click the extension's button in the toolbar to open the panel. On a managed computer, your organization may block this or require approval.

After an update or a change to a test, run `npm run build` again and reload the extension.

## Run a test

1. Open the assistant and sign in as usual. In the panel, start a session and allow access to the site.
2. Choose a sub-test. Follow its reminder to start a new chat or to stay in an earlier one.
3. Use **Attach** for the files and check that they appear. If they do not, use **Save file** and the assistant's own upload button.
4. Use **Copy prompt**, paste it into the assistant and send it. The panel never sends anything.
5. Copy the reply with the assistant's **Copy** button and paste it into the panel. Text that you select by hand loses headings and lists. The panel rebuilds them and marks the reply.
6. Check the URL of the chat. The panel reads it from the tab in front when you paste. If the assistant has no URL for each chat, tick **Not available**.
7. Optional: choose **Take screenshot** to save the visible part of the tab in front. If the browser refuses, click the extension's toolbar button once while that tab is in front. The permission ends when the tab goes to another site.
8. Choose **Complete and score**. The reply is locked, and the answer key and scoring table appear. Choose a score from 1 to 5: the panel shows what that score means in this step.

The panel saves as you work. **Save and pause** returns to the start page, where **Resume** opens the sub-test you were in. Closing the panel or the browser is also safe once the status line says "Saved".

A sub-test that continues the chat of another comes directly after it, so UI-01.1 runs a, c, b. The letters are those of the rubric.

The gauge at the top shows how complete the session is, and each domain has its own. Green is finished: scored or N/A. Orange is in progress: started, blocked or not scored yet.

Each sub-test is a page of five numbered steps: prepare, run the test, record the reply, add notes and evidence, finish. Each step says what to do and why.

Choose **N/A** if the assistant does not have the feature, or **Blocked** if something prevented the test. For a repeat, choose **Another attempt**. After two or more completed attempts, you enter the final score yourself.

### Tests that work differently

| In the panel | Meaning |
|---|---|
| **Files to load before the test** | Documents for a repository, skills, system prompts or gates. **Save all** puts them in a folder such as `UI-04.1-files` in your downloads folder. Do not attach them to the chat |
| **Messages from …** | Prompts or long conversations to send one by one. The panel remembers which ones you copied |
| **Replies** | Paste each reply at the end of the box. The panel separates them and lists every chat they came from |
| **What you saw** | The result comes from logs, settings or the interface. A URL is optional. If there is nothing to paste, use the notes |
| **Worksheets** | Forms to fill in during the test. Add the finished file under output files |
| **Do these first** | Tests whose results this one uses |

Many steps need more than the panel, such as the mock server, an administrator or the live web. The list shows this under "Also needed". In UI-04.3, the second user has no access to your results: keep the panel in your own browser profile and copy the replies over.

## Let a model recommend a score

After **Complete and score**, a model can recommend a score from 1 to 5 and explain it. It lists each requirement with a quote from the reply, and says what to check by hand. **It never fills in the score: you decide.**

1. Choose **Set up a model** on the scoring page, or **Model settings** on the start page.
2. Enter the address of an OpenAI-compatible endpoint (for example `https://your-gateway/v1`, or `http://localhost:11434/v1` for a local model), the model name and the API key. You enter the key again after you restart the browser.
   **Test connection** tries these values before you save them. It sends one short message and no test data.
3. On the scoring page, choose **Recommend a score**.

- **What is sent:** the README text, answer key, scoring table and text input files of the sub-test, the reply and your notes. For a sub-test that continues another, also the earlier reply. Screenshots and images are not sent. Nothing is sent until you ask.
- **Choose the model with care:** use an endpoint that your organization approves, and not the model you are testing.
- **Do not rely on it alone:** form your own view first, because a suggestion is easy to follow. The panel counts words, list items and headings itself, and marks quotes that are not in the reply. The rest can be wrong.
- **Tests that depend on logs or settings**, such as UI-10.1: write what you saw in the notes. Without evidence, the model should give no score.

Each recommendation is stored with the model name, apart from your score, and appears in the report.

## Export and report

**Export** saves one DuckDB file with all sessions to your downloads folder. From the project root:

```bash
uv run shared/unpack_results.py ~/Downloads/assistant-eval-20261207-150000.duckdb
```

This creates a folder for each session in `results/`, with the replies, the files and `report.md`. The report shows how complete the session is, the URL of each chat, the score of each step, and the output of checkers that need only the reply (UI-01.1, UI-02.1c, UI-04.3a and b, UI-04.5b and c, UI-07.4a and c). Run the other checkers by hand, as the READMEs say. N/A does not count. A step with blocked or unscored sub-tests has no score yet.

You can also query the export with DuckDB. The tables are in [schema.sql](schema.sql).

## Where the data is

- Results stay in this browser profile, in a DuckDB file in the browser's private storage (OPFS). **If you remove the extension or clear its data, they are gone.** Export after each session.
- Only one window can have the panel open.
- The panel contacts only the model endpoint you set up, and only when you ask for a recommendation. It can read only the sites you allow, and tabs where you click its toolbar button. It records only URLs of the assistant's site.
- Exports contain replies and chat URLs, which can include internal identifiers. Treat them as internal.

| Permission | Use |
|---|---|
| `sidePanel` | Show the panel |
| `storage` | Keep the API key of the scoring model in memory until the browser closes |
| `activeTab` | Take a screenshot of a tab where you clicked the toolbar button |
| `unlimitedStorage` | Keep the results |
| `downloads` | Export, and Save file |
| `scripting`, and the sites you allow | Attach files, read the URL of the chat, and reach the scoring model |

## Change it

| File | Content |
|---|---|
| `panel.js` | Views and workflow |
| `store.js`, `schema.sql` | DuckDB on OPFS |
| `judge.js` | Prompt, request and checks for score recommendations. Raise `PROMPT_VERSION` when you change the prompt |
| `attach.js` | Puts a file into the assistant's page |
| `markdown.js` | Shows READMEs, and turns pasted HTML into Markdown |
| `overrides.json` | What the READMEs do not say in a regular way: the role of each file, chats to continue, tests to do first. `build_panel.py` explains the entries |
| `../generators/build_panel.py` | Builds `data/` from the READMEs. It stops if a step has files whose role is not clear |

Keep DuckDB-Wasm at 1.32.0 unless the tests pass with a newer version. Version 1.33.1-dev57.0, which npm calls `latest`, loses all data when the panel closes. The panel checks for this fault when it starts.

Run the tests after `npm run build`:

```bash
npx playwright install chromium
```

```bash
npm test
```
