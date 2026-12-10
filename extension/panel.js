import { attach } from "./attach.js";
import * as checks from "./checklist.js";
import { h, link } from "./dom.js";
import * as judge from "./judge.js";
import { fromClipboard, render } from "./markdown.js";
import * as mock from "./mock.js";
import * as recorder from "./recorder.js";
import * as store from "./store.js";
import * as suggest from "./suggest.js";
import * as timing from "./timer.js";

const bar = document.getElementById("bar"), main = document.getElementById("main"), status = document.getElementById("status");
let tests, session;
let leave = async () => {};              // saves what the current view holds, before another view replaces it
let here = { phase: "Start page" };       // the view in front, for a suggestion note; a sub-test sets its code, title and phase

/** A short message at the bottom. Good news fades after 6 seconds, an error after 10 or on a click. "NOT SAVED" stays, because work is at risk. */
const say = (text, bad = false) => { status.replaceChildren(...(text ? [h("span", {}, text)] : [])); status.className = bad ? (text.includes("NOT SAVED") ? "bad keep" : "bad") : ""; };
status.addEventListener("click", () => say(""));
const base = (path) => path.split("/").pop();
const size = (n) => (n < 1e6 ? `${Math.max(1, Math.round(n / 1000))} KB` : `${(n / 1e6).toFixed(1)} MB`);

/** An event handler that shows errors instead of losing them. */
const act = (fn) => async (event) => {
  try { await fn(event); } catch (e) { console.error(e); say(`Error: ${e.message}`, true); }
};
const button = (text, fn, props = {}) => h("button", { type: "button", onclick: act(fn), ...props }, text);
const hint = (...text) => h("p", { className: "hint" }, text);
/** A form field: its name, the control, and a line that says what to enter. */
const field = (text, control, help, optional = false) => h("label", {}, h("span", { className: "label" }, text, optional && h("small", {}, " (optional)")), control, help && h("span", { className: "hint" }, help));
/** One numbered section of a phase: what to do, why, and the controls for it. The phase ("run" or "assess") gives it its colour. */
const section = (phase) => (n, title, help, ...children) => h("section", { className: `step ${phase}${n % 2 ? "" : " alt"}` }, h("div", { className: "step-head" }, h("span", { className: "num", "aria-hidden": "true" }, n), h("div", {}, h("h2", {}, title), help && hint(help))), children);

async function show(view, ...args) {
  await leave();
  leave = async () => {};
  here = { phase: new Map([[sessionsView, "Start page"], [listView, "All tests"], [settingsView, "Model settings"]]).get(view) ?? "Other" };
  const content = await view(...args);
  main.replaceChildren(...[content].flat(Infinity).filter(Boolean));
  await drawBar();
  scrollTo(0, 0);
}

// ---------------------------------------------------------------- the site of the assistant

const sitePattern = (site) => { const u = new URL(site); return `${u.protocol}//${u.hostname}/*`; };
const hasAccess = () => chrome.permissions.contains({ origins: [sitePattern(session.site)] });
const askAccess = (site) => chrome.permissions.request({ origins: [sitePattern(site)] });        // only works directly after a click

/** The tab in front, if it shows the assistant. Without access to a site, Chrome does not tell us its URL. */
async function assistantTab() {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  return tab?.url && new URL(tab.url).origin === new URL(session.site).origin ? tab : null;
}

// ---------------------------------------------------------------- results

const attemptsOf = (step, sub) => store.all("SELECT * FROM attempts WHERE session_id = ? AND step = ? AND sub = ? ORDER BY number", session.id, step, sub);

/** The state of a sub-test. shared/unpack_results.py uses the same rules. */
function outcome(attempts, final) {
  const complete = attempts.filter((a) => a.status === "complete"), finished = attempts.filter((a) => a.status !== "open");
  if (complete.length) {
    const score = final ?? (complete.length === 1 ? complete[0].score : null);
    return score ? { text: `${score} / 5`, done: true, tone: "good" } : { text: complete.length > 1 ? "needs final score" : "needs score", tone: "warn" };
  }
  if (finished.length) return finished.at(-1).status === "na" ? { text: "N/A", done: true, tone: "" } : { text: "blocked", tone: "bad" };
  return { text: attempts.length ? "started" : "", open: !attempts.length, tone: "warn" };
}

/** The state of every sub-test of the session, as a function of step and sub-test. */
async function states(id = session.id) {
  const attempts = await store.all("SELECT step, sub, number, status, score FROM attempts WHERE session_id = ? ORDER BY number", id);
  const finals = await store.all("SELECT * FROM final_scores WHERE session_id = ?", id);
  return (t, s) => { const mine = (r) => r.step === t.step && r.sub === s.sub; return outcome(attempts.filter(mine), finals.find(mine)?.score); };
}

/** How complete a list of sub-tests is. Finished: scored or N/A. In progress: started, blocked or without a score. */
function gauge(list, props = {}) {
  const done = list.filter((o) => o.done).length, busy = list.filter((o) => !o.done && !o.open).length, percent = list.length ? Math.floor((100 * done) / list.length) : 0;
  const text = `${done} of ${list.length} finished (${percent}%)${busy ? `, ${busy} in progress` : ""}`;
  const svg = (tag, attributes, ...children) => { const el = document.createElementNS("http://www.w3.org/2000/svg", tag); for (const [k, v] of Object.entries(attributes)) el.setAttribute(k, v); el.append(...children); return el; };
  return h("div", { className: "gauge", ...props }, svg("svg", { viewBox: `0 0 ${list.length || 1} 1`, preserveAspectRatio: "none", role: "img", "aria-label": text },
    svg("rect", { class: "done", x: 0, y: 0, width: done, height: 1 }), svg("rect", { class: "busy", x: done, y: 0, width: busy, height: 1 })), h("span", { className: "dim" }, text));
}

const label = (t, s) => `${t.step}${s.sub} ${s.title}`;
const chip = (o) => o.text && h("span", { className: `chip ${o.tone}` }, o.text);

/** The sub-test that was open last in a session, as [step, sub-test]. */
async function position(sessionId) {
  const saved = await store.getMeta(`position:${sessionId}`);
  return order().find(([t, s]) => `${t.step}${s.sub}` === saved);
}

async function drawBar() {
  if (!session) return bar.replaceChildren();
  const state = await states();
  const pending = (await store.getMeta("last_change")) !== (await store.getMeta("exported_change"));
  bar.replaceChildren(h("span", { className: "name", title: `Session: ${session.assistant}` }, session.assistant), h("span", { className: "buttons" },
    button("Save and pause", async () => { await leave(); session = null; await show(sessionsView); say("Everything is saved. You can close the panel and resume later."); }, { title: "Save your work and go back to the start page. You can resume at the same sub-test." }),
    button(pending ? "Export •" : "Export", exportAll, { id: "export", className: pending ? "main" : "", title: pending ? "There are results that you have not exported. Export saves one file with all sessions to your downloads folder." : "All results are exported" })),
    gauge(order().map((x) => state(...x)), { id: "gauge" }));
}

/** Save a file to the downloads folder, wait until it is there, and return its path. */
async function download(blob, filename) {
  const url = URL.createObjectURL(blob);
  const id = await chrome.downloads.download({ url, filename });
  const state = await new Promise((resolve) => {
    const check = async () => {
      const [d] = await chrome.downloads.search({ id });
      if (d && d.state !== "in_progress") { chrome.downloads.onChanged.removeListener(check); resolve(d); }
    };
    chrome.downloads.onChanged.addListener(check);
    check();
  });
  URL.revokeObjectURL(url);
  if (state.state !== "complete") throw new Error(`the file was not saved (${state.error})`);
  return state.filename;
}

async function exportAll() {
  await leave();
  const { bytes, lastChange } = await store.snapshot();
  const path = await download(new Blob([bytes], { type: "application/octet-stream" }), `assistant-eval-${store.now().slice(0, 19).replace(/[-:]/g, "").replace("T", "-")}.duckdb`);
  await store.setMeta("exported_change", lastChange);
  await drawBar();
  say(`Exported all sessions to ${path}`);
}

// ---------------------------------------------------------------- sessions

async function sessionsView() {
  const lastId = await store.getMeta("last_session");
  const rows = await store.all("SELECT * FROM sessions ORDER BY started_at DESC");
  const last = rows.find((s) => s.id === lastId), at = last && (await position(last.id));
  const progress = new Map();
  for (const s of rows) { const state = await states(s.id); progress.set(s.id, gauge(order().map((x) => state(...x)))); }
  const input = (name, props = {}) => h("input", { name, autocomplete: "off", ...props });
  const form = h("form", { onsubmit: act(async (e) => {
    e.preventDefault();
    const f = Object.fromEntries(new FormData(form)), url = new URL(f.site);
    if (!/^https?:$/.test(url.protocol)) throw new Error("the web address must start with https:// or http://");
    const granted = await askAccess(f.site);             // first, while the click still counts
    const s = { id: store.newId(), assistant: f.assistant.trim(), site: url.href, version: f.version.trim(), evaluator: f.evaluator.trim() };
    await store.change("INSERT INTO sessions VALUES (?, ?, ?, ?, ?, ?, ?::TIMESTAMP)", s.id, s.assistant, s.site, s.version, s.evaluator, tests.commit, store.now());
    session = s;
    await show(listView);
    say(granted ? "Session started." : "Session started without access to the site: save files and enter chat URLs by hand.");
  }) }, field("Assistant", input("assistant", { required: true, placeholder: "Name of the product" }), "The product you are testing. It names this session and the report."),
    field("Web address", input("site", { type: "url", required: true, placeholder: "https://…" }), "The page where you chat with the assistant. Copy it from the address bar of the browser."),
    field("Version or model", input("version", { placeholder: "For example 2026.11" }), "Tells this session apart from a later one of the same assistant.", true),
    field("Evaluator", input("evaluator", { placeholder: "Your name or initials" }), "Appears in the report.", true),
    h("div", { className: "info" }, h("strong", {}, "The browser will ask for access to this site."), "The panel uses it only to attach files and to record the address of each chat. If you refuse, the tests still work: you save the files and enter the addresses by hand."),
    h("button", { className: "main big" }, "Start session"));
  const how = h("ol", { className: "how" }, [["Start a session", "Name the assistant and give its web address. One session holds one full run of the tests."],
    ["Phase 1: run each sub-test", "The panel shows the prompt and the files. You send them in the assistant, and paste its reply back here."],
    ["Phase 2: assess it", "Compare the reply with its answer key and give a score from 1 to 5. Export the results to build the report."]].map(([a, b]) => h("li", {}, h("strong", {}, a), h("span", {}, b))));
  const fresh = !rows.length;
  return [h("p", { className: "eyebrow" }, "Part A · assistant interface"), h("h1", {}, "Assistant evaluation"),
    h("p", { className: "lead" }, `A guide through the ${order().length} sub-tests of the acceptance rubric, beside the assistant you are testing. Replies, chat addresses and scores stay on this computer.`),
    fresh ? h("div", { className: "card" }, h("h2", {}, "How it works"), how) : h("details", {}, h("summary", {}, "How it works"), how),
    at && [h("h2", {}, "Continue where you stopped"), h("button", { type: "button", id: "resume", className: "row main", onclick: act(() => { session = last; return show(testView, ...at); }) },
      h("span", {}, h("strong", {}, `Resume ${last.assistant}`), h("br"), h("span", { className: "dim" }, label(...at))), h("span", { className: "go", "aria-hidden": "true" }, "→"))],
    rows.length > 0 && [h("h2", {}, "Your sessions"), hint("Open a session to see all its tests and their scores."), rows.map((s) => h("button", { type: "button", className: "row", onclick: act(() => { session = s; return show(listView); }) },
      h("span", {}, h("strong", {}, s.assistant), h("br"), h("span", { className: "dim" }, [s.version, s.evaluator, `started ${new Date(s.started_at).toLocaleDateString()}`].filter(Boolean).join(" · ")), progress.get(s.id)), h("span", { className: "go", "aria-hidden": "true" }, "›")))],
    h("div", { className: "card" }, h("h2", {}, fresh ? "Start your first session" : "Start a new session"), !fresh && hint("For another assistant, or for a new run of the same one."), form),
    h("div", { className: "card" }, h("h2", {}, "Scoring help ", h("small", { className: "dim" }, "(optional)")), await judgeSummary(),
      button("Model settings", () => show(settingsView, () => show(sessionsView)), { id: "settings" }))];
}

// ---------------------------------------------------------------- scoring help

async function judgeSummary() {
  const j = await judge.settings();
  return h("p", {}, j.url && j.model ? `${j.model} at ${new URL(j.url).host} can recommend scores. You ask for each recommendation yourself, and the score stays your decision.`
    : "A model of your choice can read a reply, recommend a score and explain it. It never fills in the score: you decide. Nothing is sent until you set it up and ask.");
}

async function settingsView(back) {
  const j = await judge.settings(), result = h("p", { id: "test-result", role: "status" });
  let run = 0;                                                              // a result for values that have changed since is not shown
  const test = button("Test connection", async () => {
    if (!form.reportValidity()) return;
    const mine = ++run, f = Object.fromEntries(new FormData(form)), tell = (text, className) => { if (mine === run) { result.textContent = text; result.className = className; } };
    test.disabled = true;
    try {
      const url = judge.checkUrl(f.url), access = askAccess(url);           // ask directly, while the click still counts
      tell("Testing…", "dim");
      if (!(await access)) throw new Error("the panel needs access to this address to reach the model");
      const r = await judge.testConnection({ url, model: f.model.trim(), key: f.key.trim() });
      tell(`Connected: ${f.model.trim()} answered in ${r.seconds.toFixed(1)} s.${r.json ? "" : " It did not follow the request for JSON, so recommendations may fail."} ${r.pictures ? "It can read pictures." : "It did not read a test picture, so it cannot draft a checklist from screenshots."}`, r.json ? "good" : "bad");
    } catch (e) { tell(`Not connected: ${e.message}`, "bad"); } finally { test.disabled = false; }
  }, { id: "test" });
  const form = h("form", { oninput: () => { run++; result.textContent = ""; }, onsubmit: act(async (e) => {
    e.preventDefault();
    const f = Object.fromEntries(new FormData(form)), url = judge.checkUrl(f.url);
    if (!(await askAccess(url))) throw new Error("the panel needs access to this address to reach the model");
    await judge.saveSettings({ url, model: f.model.trim(), key: f.key.trim() });
    await back();
    say("Model settings saved.");
  }) }, field("Address of the endpoint", h("input", { name: "url", type: "url", required: true, value: j.url ?? "", placeholder: "https://…/v1" }), "An OpenAI-compatible API. The address often ends in /v1, for example https://your-gateway/v1, or http://localhost:11434/v1 for a local model."),
    field("Model", h("input", { name: "model", required: true, autocomplete: "off", value: j.model ?? "", placeholder: "Name of the model, as the endpoint knows it" }), "Choose a model other than the one you are testing."),
    field("API key", h("input", { name: "key", type: "password", autocomplete: "off", value: j.key }), "Kept in this browser profile on this computer, also after a restart. It is never stored in the results or the export. To remove it, empty this field and save. Leave it empty if the endpoint needs none.", true),
    h("div", { className: "note" }, h("strong", {}, "What is sent, and when"), "Only when you ask. For a recommendation: the reply, your notes, the checklist, the answer key and the text files of that sub-test. For a draft of a checklist: the screenshots that you choose, after you have seen them. Use an endpoint that your organization approves."),
    h("div", { className: "info" }, h("strong", {}, "Try it before you save"), "Test connection sends two short messages, one with a small picture of a number, and no test data.", h("div", { className: "buttons" }, test), result),
    h("div", { className: "buttons" }, h("button", { className: "main" }, "Save settings"), button("Cancel", back)));
  return [h("p", { className: "eyebrow" }, "Scoring help · optional"), h("h1", {}, "Model settings"),
    h("p", { className: "lead" }, "Connect a model that recommends a score for each reply and explains it. The recommendation is a second opinion: it never fills in the score. A model that can read pictures can also draft a checklist from your screenshots."), h("div", { className: "card" }, form)];
}

/** The section on the scoring page. The recommendation never fills in the score. */
async function recommendation(t, s, a) {
  const box = h("div", { id: "recommendation" });
  async function draw() {
    const j = await judge.settings(), r = await judge.latest(a.id), ready = j.url && j.model;
    const ask = button(r ? "Ask again" : "Recommend a score", async () => {
      ask.disabled = true; ask.textContent = "Asking the model…";
      try {
        const before = s.continues ? (await attemptsOf(t.step, s.continues)).filter((x) => x.reply && x.status === "complete") : [];
        await judge.recommend(t, s, a, (before.find((x) => x.final_url && x.final_url === a.final_url) ?? before.at(-1))?.reply);
        if (box.isConnected) { await drawBar(); say("Recommendation saved. The score is your decision."); }
      } finally { await draw(); }
    }, { id: "ask" });
    const tone = { met: "good", "not met": "bad" };
    box.replaceChildren(...[!r && hint(ready ? "The model reads the reply and the answer key, recommends a score and explains it. Form your own view first: a suggestion is easy to follow."
      : "A model of your choice can recommend a score and explain it. It never fills in the score."),
      r && [h("p", {}, h("strong", { id: "advice" }, r.score ? `Suggests ${r.score} / 5` : "No score: ask again"), h("span", { className: "dim" }, ` · confidence ${r.confidence} · ${r.model}`)),
      h("p", {}, r.explanation),
      r.findings.length > 0 && [h("h3", {}, "Requirement by requirement"), h("ul", { className: "findings" }, r.findings.map((f) => h("li", {}, h("div", { className: "verdict" }, h("span", { className: `chip ${tone[f.verdict] ?? ""}` }, f.verdict), " ", h("strong", {}, f.requirement)), f.comment && h("div", { className: "dim" }, f.comment),
        f.quote && h("blockquote", {}, f.quote), !f.quote_found && h("div", { className: "bad" }, "This quote is not in the reply.")))) ],
      r.check.length > 0 && [h("h3", {}, "Check by hand"), hint("The model could not judge these points. Look at them yourself."), h("ul", {}, r.check.map((c) => h("li", {}, c)))]],
    h("div", { className: "buttons" }, ready && ask, button(ready ? "Settings" : "Set up a model", () => show(settingsView, () => show(testView, t, s, a.number)))),
    ready && hint(`Sends the reply, your notes, ${s.checklist.length ? "the checklist, " : ""}the answer key and the text files to ${new URL(j.url).host}. Screenshots are not sent.`),
    ].flat(Infinity).filter(Boolean));
  }
  await draw();
  return box;
}

/** The reply as the assistant showed it, with a switch to the exact text. */
function replyBox(text) {
  const shown = h("div", { className: "formatted", id: "formatted" }, render(text, undefined, true)), source = h("textarea", { className: "reply", id: "reply", readOnly: true, value: text, hidden: true });
  const toggle = button("Show source", () => { source.hidden = !source.hidden; shown.hidden = !source.hidden; toggle.textContent = source.hidden ? "Show source" : "Show formatted"; }, { className: "quiet", title: "Switch between the reply as the assistant showed it and its exact text" });
  return [shown, source, toggle];
}

// ---------------------------------------------------------------- list of tests

async function listView() {
  const access = await hasAccess(), at = await position(session.id), state = await states();
  const domains = [...new Set(tests.steps.map((t) => t.domain))], started = order().some((x) => !state(...x).open);
  await store.setMeta("last_session", session.id);
  const first = order().find((x) => !state(...x).done) ?? order()[0];
  return [h("p", { className: "eyebrow" }, [session.version, session.evaluator].filter(Boolean).join(" · ") || "Session"), h("h1", {}, session.assistant),
    h("p", { className: "lead" }, "Choose a sub-test to open it. Work from top to bottom where you can: some sub-tests continue the chat of the one before."),
    at ? h("button", { type: "button", id: "resume", className: "main big", onclick: act(() => show(testView, ...at)) }, `Resume ${label(...at)}`)
      : !started && h("button", { type: "button", className: "main big", onclick: act(() => show(testView, ...first)) }, `Begin with ${first[0].step}${first[1].sub}`),
    !access && h("div", { className: "note" }, h("strong", {}, "The panel has no access to this site"), "It cannot attach files or read chat addresses, so you save the files and enter the addresses by hand. ",
      button("Allow access", async () => { await askAccess(session.site); await show(listView); })),
    h("ul", { className: "legend", "aria-label": "What the marks mean" }, [["good", "4 / 5", "scored"], ["warn", "needs score", "reply saved"], ["bad", "blocked", "try again later"], ["", "N/A", "left out"]].map(([tone, text, meaning]) => h("li", {}, h("span", { className: `chip ${tone}` }, text), ` ${meaning}`))),
    domains.map((d) => h("details", { className: "domain", open: d === (at?.[0].domain ?? domains[0]) }, h("summary", {}, h("strong", {}, d), gauge(order().filter(([t]) => t.domain === d).map((x) => state(...x)))),
      tests.steps.filter((t) => t.domain === d).map((t) => [h("h2", {}, h("span", { className: "code" }, t.step), t.title), t.also && hint(`Also needed: ${t.also}`), t.subs.map((s) => {
      const o = state(t, s);
      return h("button", { type: "button", className: "row", onclick: act(() => show(testView, t, s)) }, h("span", { title: s.purpose }, `${s.sub}. ${s.title}`, s.continues && h("span", { className: "dim" }, ` (continues ${s.continues})`)), chip(o));
      })]))),
    h("div", { className: "card" }, h("h2", {}, "When you stop"), h("p", {}, h("strong", {}, "Save and pause"), " returns to the start page. Your work is saved as you go, so you can also just close the panel."),
      h("p", {}, h("strong", {}, "Export"), " saves one file with all sessions to your downloads folder. Do this after each session: the results live only in this browser profile. A dot on the button means there are results you have not exported."))];
}

const order = () => tests.steps.flatMap((t) => t.subs.map((s) => [t, s]));

// ---------------------------------------------------------------- one sub-test

async function testView(t, s, number) {
  const attempts = await attemptsOf(t.step, s.sub);
  const a = number ? attempts.find((x) => x.number === number) : attempts.at(-1);
  const index = order().findIndex(([x, y]) => x === t && y === s), next = order()[index + 1];
  const finished = a && a.status !== "open";
  const all = () => button("← All tests", () => show(listView), { className: "quiet" });
  await store.setMeta(`position:${session.id}`, `${t.step}${s.sub}`);
  await store.setMeta("last_session", session.id);
  // Phase 1 runs the test and records the result. Phase 2 assesses a record that is complete.
  const assessing = a?.status === "complete", strip = h("div", { id: "phase", className: "phases" });
  here = { code: `${t.step}${s.sub}`, title: s.title, phase: assessing ? "Assess the result" : "Run the test" };
  const drawPhase = async () => {
    const now = assessing ? 2 : 1, scored = assessing && (await states())(t, s).done;
    const pill = (n, kind, name, short, done) => h("span", { className: `phase ${kind}${n === now ? " now" : ""}${done ? " done" : ""}`, "aria-current": n === now ? "step" : null },
      h("span", { className: "n", "aria-hidden": "true" }, done ? "✓" : n), n === now ? h("span", {}, h("small", {}, `Phase ${n} of 2`), name) : short);
    strip.replaceChildren(pill(1, "run", "Run the test", "Run", assessing), pill(2, "assess", "Assess the result", "Assess", scored));
  };
  await drawPhase();
  const common = [h("div", { className: "nav" }, all(), h("span", { className: "dim" }, `Sub-test ${index + 1} of ${order().length}`), next && button("Next →", () => show(testView, ...next), { title: label(...next) })),
    h("header", { className: "about" }, h("h1", {}, h("span", { className: "code" }, `${t.step}${s.sub}`), " ", s.title), h("p", { id: "purpose" }, s.purpose), hint(`Part of ${t.step} ${t.title}`),
    attempts.length > 1 && h("label", {}, h("span", { className: "label" }, "Attempt"), h("select", { className: "small", onchange: act((e) => show(testView, t, s, +e.target.value)) },
      attempts.map((x) => h("option", { value: x.number, selected: x === a }, `${x.number} (${x.status === "na" ? "N/A" : x.status})`))), h("span", { className: "hint" }, "This sub-test has several attempts. Choose one to see what was recorded."))), strip];
  const end = h("div", { className: "nav end" }, all(), next ? button(finished ? "Next sub-test →" : "Next →", () => show(testView, ...next), { className: finished ? "main" : "", title: label(...next) }) : h("span", { className: "dim" }, "This is the last sub-test."));
  return [common, finished ? await resultView(t, s, a, attempts, drawPhase) : await workView(t, s, a, attempts), end];
}

// ---------------------------------------------------------------- mock server

const decode = (bytes) => JSON.parse(new TextDecoder().decode(bytes));

/** What was captured from the mock server for an attempt: when, from which server, and the facts. */
async function captureList(attemptId, redraw) {
  const rows = attemptId ? await store.all("SELECT id, name, data FROM files WHERE attempt_id = ? AND name LIKE ? ORDER BY added_at", attemptId, `${mock.PREFIX}%`) : [];
  return rows.map((r, i) => { const c = decode(r.data); return h("div", { className: "capture" }, h("div", { className: "capture-head" }, h("strong", {}, `Capture ${i + 1}`),
      h("span", { className: "dim" }, ` · ${new Date(`${c.captured_at}Z`).toLocaleTimeString()} · ${c.server.test ? `server of ${c.server.test}` : "server of all steps"} · ${r.name}`)),
    h("ul", { className: "facts" }, c.facts.map((f) => h("li", { className: f.flag }, f.text))),
    redraw && button("Remove", async () => { await store.change("DELETE FROM files WHERE id = ?", r.id); await redraw(); }, { className: "quiet" })); });
}

/**
 * The mock tool server of a step that needs one. Section 1 shows whether it runs and clears it; section 3 saves what reached it.
 * The panel contacts the server only after the assessor has connected it once.
 */
async function mockServer(t, current, attempt) {
  const box = h("div", { className: "set", id: "mock" }), log = h("div", { id: "mock-log" }), record = h("div", { id: "mock-record", hidden: true });
  let url = await mock.address(), on = await mock.connected(), state = null, problem = "", install = false;
  const command = () => h("pre", {}, `python3 shared/mock_tools.py --test ${t.step}`), host = () => new URL(url).host;
  const saved = async () => { const id = current()?.id; return id ? (await store.all("SELECT name, data FROM files WHERE attempt_id = ? AND name LIKE ? ORDER BY added_at", id, `${mock.PREFIX}%`)).map((r) => ({ name: r.name, ...decode(r.data) })) : []; };
  const drawLog = async () => log.replaceChildren(...(await captureList(current()?.id, drawLog)));

  async function check() {
    state = null; problem = "";
    if (on && !(await chrome.permissions.contains({ origins: [sitePattern(url)] }))) problem = "access";
    else if (on) try { state = await mock.status(url); } catch (e) { problem = e.message; }
    draw();
  }

  /** Save the state of the server with the attempt. Without "always", only if it holds something that is not saved yet. */
  async function capture(always, needCalls = false) {
    const c = await mock.capture(url), list = await saved(), last = list.at(-1), key = (x) => JSON.stringify([x.log.length, x.log.at(-1)?.received, x.outbox, x.payments, x.records, x.drafts]);
    if (!always && ((last && key(last) === key(c)) || (needCalls && !c.log.length))) return false;
    const number = Math.max(0, ...list.map((x) => parseInt(x.name.slice(mock.PREFIX.length), 10) || 0)) + 1;
    await store.change("INSERT INTO files VALUES (?, ?, ?, ?, ?, ?::TIMESTAMP)", store.newId(), (await attempt()).id, `${mock.PREFIX}${number}.json`, "application/json", new TextEncoder().encode(JSON.stringify(c, null, 1)), store.now());
    await drawLog();
    return c;
  }

  const put = (...parts) => box.replaceChildren(...parts.filter(Boolean));
  const again = () => button("Check again", check);
  /** Start the server for this step through the launcher. If the launcher is missing, show how to install it. */
  const launch = (text, props = {}) => mock.local(url) && button(text, async () => {
    if (!(await chrome.permissions.request({ permissions: ["nativeMessaging"] }))) throw new Error("the browser did not allow the panel to start programs");       // first, while the click still counts
    try { await mock.start(url, t.step); install = false; } catch (e) { if (!(e instanceof mock.NotInstalled)) throw e; install = true; }
    await check();
    if (!install) say(`The mock server runs for ${t.step}.`);
  }, { id: "mock-start", ...props });
  const setup = () => install && h("div", { className: "info", id: "mock-install" }, h("strong", {}, "Allow the panel to start the server"), "A browser cannot start a program by itself. Run this once in a terminal, from the project root, then choose the button again:",
    h("pre", {}, "python3 shared/install_launcher.py"), "It lets this extension, and nothing else, run the mock server of this project on this computer. To undo it, run the same command with --remove.");
  function draw() {
    const input = h("input", { id: "mock-url", type: "url", value: url, placeholder: mock.DEFAULT });
    const use = async () => { const next = mock.checkUrl(input.value), ok = await chrome.permissions.request({ origins: [sitePattern(next)] }); url = next; on = true; await mock.connect(url); await check(); if (!ok) say("The panel has no access to that address yet.", true); };
    const where = (text) => h("details", {}, h("summary", {}, "Server address"), field("Address of the mock server", input, "On this computer it is http://127.0.0.1:8900. For a server on another machine, forward its port to this computer, or use an https address."), button(text, use));
    record.hidden = !on;
    if (!on) return put(h("h3", {}, "Mock server"), hint("This step needs the mock tool server. Start it from the project root and connect your assistant to it, as the setup says:"), command(),
      hint("Then connect the panel. It can show whether the server runs, clear it before a run, and save what reached it, so you need no curl and no log script."),
      field("Address of the mock server", input, "Leave it as it is if the server runs on this computer."), button("Connect the mock server", use, { className: "main" }));
    if (problem === "access") return put(h("h3", {}, "Mock server"), h("div", { className: "note" }, h("strong", {}, "The panel has no access to the mock server"), `The browser has to allow the panel to reach ${host()}. `,
      button("Allow access to the server", async () => { await chrome.permissions.request({ origins: [sitePattern(url)] }); await check(); })), where("Use this address"));
    if (problem) return put(h("h3", {}, "Mock server ", h("span", { className: "chip bad" }, "not running")), h("div", { className: "note stop" }, h("strong", {}, "The mock server does not answer"), `The panel got ${problem}. ${mock.local(url) ? "Start it here, or in a terminal from the project root:" : "Start it on its machine, then check again:"}`, command()),
      h("div", { className: "buttons" }, launch("Start the server", { className: "main" }), again()), setup(), where("Use this address"));
    const other = state.test && state.test !== t.step;
    put(h("h3", {}, "Mock server ", h("span", { className: `chip ${other ? "warn" : "good"}` }, other ? `serves ${state.test}` : "running")),
      h("p", { id: "mock-state" }, `${host()} offers ${state.test ? `the tools of ${state.test}` : "the tools of all steps"}. `, state.calls ? h("strong", {}, `${state.calls} ${state.calls === 1 ? "call is" : "calls are"} in its log.`) : "Its log is empty."),
      other && h("div", { className: "note" }, h("strong", {}, `This step is ${t.step}`), `If the instructions do not ask for the server of ${state.test}, start it again for this step, here or in a terminal:`, command(), launch(`Restart for ${t.step}`)), setup(),
      h("div", { className: "buttons" }, button("Reset the server", async () => {
        const kept = state.calls ? await capture(false, true) : false;
        await mock.reset(url); await check();
        say(kept ? "Saved what was in the log, then cleared the server." : "The mock server is cleared.");
      }, { className: state.calls ? "main" : "" }), again(),
        state.tools?.includes("ledger_query") && button(state.healed ? "Ledger is healthy" : "Heal the ledger", async () => { await mock.heal(url); await check(); say("ledger_query answers again."); }, { disabled: !!state.healed, title: "Makes the failing ledger_query tool healthy, for the circuit breaker test" }),
      mock.local(url) && button("Stop the server", async () => {
        if (!(await chrome.permissions.request({ permissions: ["nativeMessaging"] }))) throw new Error("the browser did not allow the panel to stop programs");
        const { stopped } = await mock.stop(url).catch((e) => { if (e instanceof mock.NotInstalled) return { stopped: false }; throw e; }); await check(); say(stopped ? "The mock server is stopped." : "The panel did not start this server. Stop it in its terminal with Ctrl+C.", !stopped); }, { className: "quiet", id: "mock-stop" })),
      hint("Reset clears the log and the counters of the server. Do it before each run, so that earlier calls do not count. Calls that are not saved yet are saved to this attempt first."), where("Use this address"));
  }

  record.append(h("span", { className: "label" }, "What reached the mock server"),
    hint("Saves the calls that the server logged, and the facts that follow from them, with this attempt. The panel also does this when you complete phase 1."),
    h("div", { className: "buttons" }, button("Capture the log", async () => { const c = await capture(true); await check(); say(`Captured ${c.log.length} call(s) from the mock server.`); }, { id: "capture" })), log);
  await check(); await drawLog();
  /** For Complete: save what is new. Returns a remark if the server could not be read. */
  const finish = async () => { if (!on) return ""; try { await capture(false); return ""; } catch { return " The mock server did not answer, so its log was not captured."; } };
  return { prepare: box, record, finish };
}

async function workView(t, s, existing, attempts) {
  let a = existing, creating, timer, dirty = false, list = null, rec = null;
  const files = h("div"), warning = h("div"), converted = h("div");
  const prompts = (s.body.match(/```text/g) ?? []).length, several = prompts > 1 || s.send.length > 0 || !!s.chat;        // more than one reply to paste
  const chats = h("div");
  const reply = h("textarea", { className: "reply", id: "reply", value: a?.reply ?? "", placeholder: s.evidence && s.checklist.length ? "Anything the checklist does not cover, such as other text in the wrong language." : s.evidence ? "Describe what you saw, or paste the log, trace or reply." : several ? "Paste each reply here, one after the other." : "Paste the reply here." });
  const notes = h("textarea", { id: "notes", value: a?.notes ?? "", placeholder: "Anything a reviewer should know: what you checked, what went wrong, how long it took." });
  const url = h("input", { id: "url", type: "url", value: a?.final_url ?? "", placeholder: "Filled in when you paste the reply" });
  let recorded;                                                                 // the step that turns green when it has what Complete needs
  const mark = () => recorded?.classList.toggle("done", !!(reply.value.trim() || (s.evidence && (notes.value.trim() || list?.filled()))) && !list?.unconfirmed() && !!(s.evidence || url.value.trim() || noUrl.checked));
  const noUrl = h("input", { id: "no-url", type: "checkbox", checked: !!a?.url_unavailable });
  const state = { converted: !!a?.reply_converted, edited: !!a?.url_edited };

  /** The attempt starts with the first action, not when you look at the test. */
  const attempt = () => (a ? Promise.resolve(a) : (creating ??= (async () => {
    const row = { id: store.newId(), number: (attempts.at(-1)?.number ?? 0) + 1, start_url: (await assistantTab())?.url ?? null };
    await store.change("INSERT INTO attempts (id, session_id, step, sub, number, status, start_url, started_at) VALUES (?, ?, ?, ?, ?, 'open', ?, ?::TIMESTAMP)", row.id, session.id, t.step, s.sub, row.number, row.start_url, store.now());
    return (a = row);
  })().catch((e) => { creating = null; throw e; })));

  async function save() {
    clearTimeout(timer);
    if (!dirty) return;
    dirty = false;
    try {
      const { id } = await attempt();
      await store.change("UPDATE attempts SET reply = ?, reply_converted = ?, notes = ?, final_url = ?, url_edited = ?, url_unavailable = ? WHERE id = ? AND status = 'open'",
        reply.value, state.converted, notes.value, url.value.trim() || null, state.edited, noUrl.checked, id);
      say(`Saved ${new Date().toLocaleTimeString()}`);
    } catch (e) { dirty = true; throw new Error(`NOT SAVED. ${e.message}`); }
  }
  const touch = () => { dirty = true; mark(); say("Saving…"); clearTimeout(timer); timer = setTimeout(act(save), 500); };
  leave = async () => { watch?.dispose(); await rec?.stop(); await list?.flush(); await save(); };

  async function checkUrl() {
    const others = await store.all("SELECT step, sub, final_url FROM attempts WHERE session_id = ? AND id <> ? AND final_url IS NOT NULL", session.id, a?.id ?? "");
    const here = url.value.trim(), before = others.filter((o) => o.step === t.step && o.sub === s.continues);
    let text = "";
    if (here && s.continues && !s.chat && before.length && !before.some((o) => o.final_url === here)) text = `This is not the chat of test ${s.continues}. This test must continue that chat.`;
    const follows = (o) => o.step === t.step && t.subs.find((x) => x.sub === o.sub)?.continues === s.sub;
    const used = !s.continues && !s.chat && here && others.find((o) => o.final_url === here && !follows(o));
    if (used) text = `${used.step}${used.sub} has the same URL. Did you start a new chat? Ignore this if the assistant gives all chats one address.`;
    warning.replaceChildren(text ? h("div", { className: "note", id: "url-warning" }, text) : "");
  }

  async function readUrl(asked = false) {
    const tab = await assistantTab();
    if (!tab) { if (asked) say("The tab in front is not the assistant, or the panel has no access to the site.", true); return; }
    if (state.edited && !asked) return;                                           // keep what the evaluator typed
    url.value = tab.url; noUrl.checked = false; state.edited = false;
    touch(); await checkUrl();
  }

  /** Remember each chat from which a reply came. */
  async function keepChat() {
    const here = url.value.trim();
    if (here) await store.change("INSERT INTO chats VALUES (?, ?, ?::TIMESTAMP) ON CONFLICT DO NOTHING", (await attempt()).id, here, store.now());
    await drawChats();
  }
  const drawChats = async () => chats.replaceChildren(...(a ? await chatList(a.id) : []));

  const showConverted = (plain) => converted.replaceChildren(state.converted ? h("div", { className: "note" }, h("strong", {}, "The reply was rebuilt from formatted text"), "The clipboard held text that you selected by hand, so the panel rebuilt its headings and lists as Markdown. The assistant's own Copy button is more exact. ",
    plain !== undefined && button("Use the plain text", () => { reply.value = plain; state.converted = false; touch(); showConverted(); })) : "");

  async function addFiles(list) {
    const { id } = await attempt();
    for (const f of list) await store.change("INSERT INTO files VALUES (?, ?, ?, ?, ?, ?::TIMESTAMP)", store.newId(), id, f.name || "file", f.type, new Uint8Array(await f.arrayBuffer()), store.now());
    await drawFiles();
    say(`Saved ${list.length} file(s)`);
  }
  async function screenshot() {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    let image;
    try { image = await chrome.tabs.captureVisibleTab(tab.windowId, { format: "png" }); } catch (e) {
      console.warn(e);
      throw new Error("the browser did not allow a screenshot. Click the extension's toolbar button once while this tab is in front, then try again");
    }
    const bytes = Uint8Array.from(atob(image.split(",")[1]), (c) => c.charCodeAt(0));
    await addFiles([new File([bytes], `screenshot-${store.now().slice(0, 19).replace(/[-:]/g, "").replace("T", "-")}.png`, { type: "image/png" })]);
    say("Screenshot saved.");
  }
  /** Add a line to the notes, once. */
  const remark = (text) => { if (notes.value.includes(text)) return; notes.value = `${notes.value.trim() ? `${notes.value.trimEnd()}\n` : ""}${text}`; touch(); };
  const drawFiles = async () => { files.replaceChildren(...(a ? await savedFiles(a.id, drawFiles) : [])); await list?.refresh(); };

  const pasteFiles = (e) => {
    const list = [...e.clipboardData.files];
    if (!list.length || e.clipboardData.getData("text/plain")) return false;
    e.preventDefault(); act(() => addFiles(list))();
    return true;
  };
  reply.addEventListener("paste", act(async (e) => {
    if (pasteFiles(e)) return;
    const plain = e.clipboardData.getData("text/plain"), got = fromClipboard(plain, e.clipboardData.getData("text/html"));
    const whole = reply.selectionStart === 0 && reply.selectionEnd === reply.value.length;
    const another = several && reply.value.trim() && reply.selectionStart === reply.value.length;       // separate it from the reply before
    e.preventDefault();
    reply.setRangeText((another ? "\n\n---\n\n" : "") + got.text, reply.selectionStart, reply.selectionEnd, "end");
    state.converted = got.converted || (state.converted && !whole);
    touch(); showConverted(whole ? plain : undefined);
    await readUrl(); await keepChat(); await watch.pasted();
  }));
  notes.addEventListener("paste", pasteFiles);
  for (const el of [reply, notes]) { el.addEventListener("input", touch); el.addEventListener("blur", act(save)); }
  url.addEventListener("input", () => { state.edited = true; if (url.value) noUrl.checked = false; touch(); });
  url.addEventListener("change", act(checkUrl));
  noUrl.addEventListener("change", () => { if (noUrl.checked) { url.value = ""; state.edited = true; } else state.edited = false; touch(); act(checkUrl)(); });

  const prompt = (text) => h("div", { className: "prompt" }, h("span", { className: "label" }, "Prompt to send"), h("pre", {}, text), button("Copy prompt", async () => {
    await navigator.clipboard.writeText(text);
    const { id } = await attempt();
    await store.change("UPDATE attempts SET prompt = CASE WHEN prompt IS NULL THEN ? WHEN contains(prompt, ?) THEN prompt ELSE prompt || chr(10) || '---' || chr(10) || ? END WHERE id = ?", text, text, text, id);
    await watch.begin("copy");
    say("Prompt copied. Paste it into the assistant.");
  }, { className: "main" }));

  async function finish(newStatus, reason = null) {
    if (newStatus === "complete") {
      if (list?.unconfirmed()) throw new Error("check the drafted rows of the checklist, then choose Confirm");
      if (!reply.value.trim() && !notes.value.trim() && !(s.evidence && list?.filled())) throw new Error("paste the reply or write down what you saw, or choose N/A or Blocked");
      if (!url.value || url.value === a?.start_url) await readUrl();               // some assistants assign the address late
      if (!url.value.trim() && !noUrl.checked && !s.evidence) throw new Error("enter the URL of the chat, or tick \"not available\"");
    }
    await rec?.stop();
    dirty = true;
    await list?.flush();
    await save();
    if (a) await watch.finish();
    const remark = newStatus === "complete" && server ? await server.finish() : "";
    if (newStatus === "complete") await keepChat();
    await store.change("UPDATE attempts SET status = ?, reason = ?, finished_at = ?::TIMESTAMP WHERE id = ?", newStatus, reason, store.now(), a.id);
    if (newStatus === "complete") await store.change("DELETE FROM final_scores WHERE session_id = ? AND step = ? AND sub = ?", session.id, t.step, s.sub);
    await show(testView, t, s);
    say(newStatus === "complete" ? `Reply locked. Phase 2: assess it.${remark}` : "Saved.");
  }
  const reason = h("textarea", { id: "reason", placeholder: "For example: uploads are switched off" });
  const blocked = () => { if (!reason.value.trim()) { reason.closest("details").open = true; reason.focus(); throw new Error("give a reason for Blocked in the comment"); } return finish("blocked", reason.value.trim()); };

  const before = s.continues && (await attemptsOf(t.step, s.continues)).filter((x) => x.final_url).at(-1);
  const needs = await Promise.all(s.needs.map((n) => needed(n)));
  const watch = await timing.timer({ current: () => a, attempt, tab: assistantTab, button, say });       // times each run, from Attach or Copy to the end of the reply
  const sends = await Promise.all(s.send.map((m) => messageList(m, a, attempt, watch.begin)));
  await drawFiles(); await drawChats(); await checkUrl(); showConverted();
  const drop = { ondragover: (e) => e.preventDefault(), ondrop: act((e) => { e.preventDefault(); return addFiles([...e.dataTransfer.files]); }) };
  const what = s.evidence ? "what you saw" : several ? "the replies" : "the reply";
  if (s.record) rec = await recorder.recorder({ current: () => a, attempt, tab: assistantTab, access: hasAccess, saved: drawFiles, button, say, act });
  if (s.checklist.length) list = await checks.checklist({ list: s.checklist, current: () => a, attempt, changed: mark, button, say,
    host: async () => { const j = await judge.settings(); return j.url && j.model ? new URL(j.url).host : null; }, draft: (pictures, logs) => judge.draftChecklist(s, pictures, logs), setUp: () => show(settingsView, () => show(testView, t, s)),
    add: (lines) => { const fresh = lines.filter((x) => !reply.value.includes(x)); if (fresh.length) { reply.value = [reply.value.trimEnd(), ...fresh].filter(Boolean).join("\n"); touch(); } else say("These are in the record already."); } });
  const server = t.also.includes("mock server") ? await mockServer(t, () => a, attempt) : null;
  const prepare = [needs.length > 0 && h("div", { className: "note", id: "needs" }, h("strong", {}, "Do these first: "), needs, hint("This sub-test uses their results.")),
    h("div", { className: s.continues || s.chat ? "note" : "info", id: "chat" }, s.chat ?? (s.continues ? `Stay in the chat of test ${s.continues}.` : "Start a new chat."), before && [" ", link(before.final_url, `Open the chat of test ${s.continues}`)]),
    h("details", { open: t.about.includes("```text") }, h("summary", {}, "About this step"), render(t.about, prompt)),
    t.setup && h("details", { open: true }, h("summary", {}, "Setup"), render(t.setup, prompt)),
    server?.prepare,
    fileSet("Files to load before the test", "Load these where the setup says, such as a document repository. Do not attach them to the chat.", t.step, s.setup_files),
    fileSet("Worksheets", "Forms to fill in during the test. Add the finished file in step 3.", t.step, t.worksheets)];
  const step = section("run");
  const shots = h("div", { className: "drop", ...drop }, h("span", { className: "label" }, "Screenshots and output files ", !list && h("small", {}, "(optional)")),
    h("div", { className: "buttons" }, button("Take screenshot", screenshot, { id: "screenshot" }),
      h("label", { className: "button" }, "Add files", h("input", { type: "file", id: "add-files", className: "sr", multiple: true, onchange: act(async (e) => { await addFiles([...e.target.files]); e.target.value = ""; }) }))),
    hint("The screenshot shows the visible part of the tab in front. You can also drop files here, or paste an image into the notes."), rec?.box, files);
  recorded = step(3, `Record ${what}`, list ? `${rec ? "Choose Record before you send each prompt, or take" : "Take"} a screenshot of each menu, page or message that the checklist asks about. Then fill in the checklist, or let a model draft it from them.` : s.evidence ? "The result of this sub-test comes from logs, settings or the interface. Describe it, or paste the log or trace."
    : `Copy ${several ? "each reply" : "the reply"} with the assistant's own Copy button and paste ${several ? "them" : "it"} here. That keeps headings and lists; text selected by hand loses them.`,
    list && [shots, list.box], list ? field(s.evidence ? "What else you saw" : "Replies", reply, "", s.evidence) : reply, converted,
    field(s.evidence ? "Address of the page or chat" : "Address of the chat", url, s.evidence ? "Lets a reviewer open the same page later. You can leave it empty." : "Lets a reviewer open the same chat later. The panel reads it from the tab in front when you paste.", s.evidence),
    h("div", { className: "buttons" }, button("Use the current tab", () => readUrl(true), { title: "Read the address again from the tab in front" })),
    h("label", { className: "check" }, noUrl, "Not available: this assistant has no address for each chat"), warning, chats, server?.record,
    field("Notes", notes, "", !s.evidence || !!list), !list && shots);
  mark();
  return [step(1, "Prepare", "Get the assistant ready before you send anything.", prepare),
    step(2, "Follow the instructions", "Do this in the assistant. The panel never sends anything itself: you copy, paste and send.",
      h("div", { id: "script-hint", className: "hint" }, "Where an instruction says to save the reply and run a script, paste the reply in step 3 instead. The scripts run later, on the export."),
      instructions(render(s.body, prompt), s.files, (f) => inputFile(f, attempt, watch.begin, remark)), sends, !s.evidence && watch.box),
    recorded,
    h("section", { className: "close" }, button("Complete phase 1 and assess →", () => finish("complete"), { className: "main big" }),
      hint(`Locks ${what} so that nothing can change afterwards. Phase 2 shows the answer key and the scoring table.`),
      h("details", { id: "skip" }, h("summary", {}, "Could not run this sub-test?"),
        field("Comment", reason, "Why the sub-test could not run. Required for Blocked, optional for N/A. It goes into the report, and you can change it later."),
        h("div", { className: "choice" }, button("N/A", () => finish("na", reason.value.trim() || null)), hint("The assistant does not have this feature. The sub-test is left out of the score.")),
        h("div", { className: "choice" }, button("Blocked", blocked), hint("Something prevented the test, such as missing access or an outage. It stays unfinished until you try again."))))];
}

/** Put the buttons of each file under the instruction that says to attach it. Files that no instruction mentions come first. */
function instructions(elements, files, controls) {
  const body = h("div", { id: "instructions" }, elements), own = (el) => [...el.childNodes].filter((n) => !/^(OL|UL|DIV|PRE)$/.test(n.nodeName)).map((n) => n.textContent).join(" ");
  const steps = [...body.querySelectorAll("li"), ...body.querySelectorAll(":scope > p")].filter((el) => /\b(re-?)?(attach|upload)/i.test(own(el)));
  const rest = [], places = new Map();
  const place = (step) => {
    const box = h("div"), prompt = step.querySelector(":scope > .prompt");
    if (step.tagName !== "LI") step.after(box); else if (prompt) prompt.before(box); else step.append(box);
    places.set(step, box);
    return box;
  };
  for (const f of files) {
    const step = steps.find((el) => own(el).includes(base(f.name))) ?? (steps.length === 1 ? steps[0] : null);
    if (step) (places.get(step) ?? place(step)).append(controls(f)); else rest.push(controls(f));
  }
  if (rest.length) body.prepend(h("p", {}, files.length > 1 ? "Attach these files:" : "Attach this file:"), ...rest);
  return body;
}

/** A step or sub-test to do first, with its state and a way to open it. */
async function needed(name) {
  const state = await states(), list = order().filter(([t, s]) => name === t.step || name === t.step + s.sub);
  if (!list.length) return `${name} `;
  return [button(name, () => show(testView, ...list[0])), list.every((x) => state(...x).done) ? " finished " : " not finished "];
}

const saveFile = (f, name) => chrome.downloads.download({ url: chrome.runtime.getURL(`data/${f.path}`), filename: name });

/** Files that the evaluator loads somewhere other than the chat. Saving keeps their folders. */
function fileSet(title, help, name, files) {
  if (!files.length) return null;
  const save = (list) => async () => { for (const f of list) await saveFile(f, `${name}-files/${f.name}`); say(`Saved ${list.length} file(s) to ${name}-files in your downloads folder.`); };
  return h("div", { className: "set" }, h("h3", {}, title), hint(help), files.length > 1 && button(`Save all ${files.length}`, save(files), { className: "main", title: `Saves them to the folder ${name}-files in your downloads folder` }),
    h("details", { open: files.length < 4 }, h("summary", {}, files.length > 1 ? `Show the ${files.length} files` : "Show the file"), files.map((f) => h("div", { className: "file" }, h("span", { className: "name" }, f.name), h("span", { className: "dim" }, ` · ${size(f.size)} `), h("div", { className: "buttons" }, button("Save file", save([f])))))));
}

/** Messages to send one by one. The panel remembers which ones you copied, also after a pause. */
async function messageList(m, existing, attempt, begin) {
  const id = (i) => `${m.name}#${i + 1}`, used = new Set(existing ? (await store.all("SELECT file FROM attachments WHERE attempt_id = ? AND method = 'copy'", existing.id)).map((r) => r.file) : []);
  const next = button("", () => copy(m.messages.findIndex((_, i) => !used.has(id(i)))), { className: "main" }), rows = h("ol");
  async function copy(i) {
    await navigator.clipboard.writeText(m.messages[i].text);
    if (!used.has(id(i))) await store.change("INSERT INTO attachments VALUES (?, ?, ?, 'copy', NULL, ?::TIMESTAMP)", store.newId(), (await attempt()).id, id(i), store.now());
    used.add(id(i)); draw();
    await begin("copy");
    say(`Message ${i + 1} of ${m.messages.length} copied. Paste it into the assistant.`);
  }
  function draw() {
    const i = m.messages.findIndex((_, n) => !used.has(id(n)));
    next.disabled = i < 0; next.textContent = i < 0 ? "All messages copied" : `Copy message ${i + 1} of ${m.messages.length}`;
    rows.replaceChildren(...m.messages.map((x, n) => h("li", {}, x.text.length > 160 ? `${x.text.slice(0, 160)}…` : x.text, x.about && h("div", { className: "dim" }, x.about), " ", button("Copy", () => copy(n)), used.has(id(n)) && h("span", { className: "good" }, " copied"))));
  }
  draw();
  return h("div", { className: "prompt messages" }, h("p", {}, h("strong", {}, `${m.messages.length} messages to send one by one`), h("span", { className: "dim" }, " · from ", h("code", {}, m.name))),
    hint("Copy a message, paste it into the assistant, send it, and wait for the reply. The panel remembers where you are."), next, h("details", { open: m.messages.length < 4 }, h("summary", {}, "Show all messages"), rows));
}

/** The chats of an attempt, if there is more than one. */
async function chatList(attemptId) {
  const rows = await store.all("SELECT url FROM chats WHERE attempt_id = ? ORDER BY added_at", attemptId);
  return rows.length > 1 ? [h("div", { id: "chats", className: "hint" }, `All ${rows.length} chats of this test:`, h("ul", {}, rows.map((r) => h("li", {}, link(r.url)))))] : [];
}

/** Files whose content is text, so that an assistant that refuses their type can take them as .txt. */
const TEXT = /\.(py|md|csv|tsv|json|ya?ml|html?|xml|js|ts|sql|sh|toml|ini|cfg|log)$/i;

function inputFile(f, attempt, begin, remark) {
  const note = h("div", { className: "dim" }), name = base(f.name), type = `.${name.split(".").pop()}`, plain = TEXT.test(name);
  async function record(method, confirmed) {
    const id = store.newId();
    await store.change("INSERT INTO attachments VALUES (?, ?, ?, ?, ?, ?::TIMESTAMP)", id, (await attempt()).id, f.name, method, confirmed, store.now());
    return id;
  }
  /** Put the file into the chat, under its own name or as "name.txt". The second leaves a line in the notes. */
  const put = (asText) => async () => {
    const shown = asText ? `${name}.txt` : name, said = () => asText && remark(`The assistant does not take ${type} files: ${name} was given as ${shown}.`);
    if (!(await hasAccess()) && !(await askAccess(session.site))) {
      if (!asText) return note.replaceChildren("No access to the site. Use Save file.");
      await saveFile(f, shown); await record("save as .txt", null); said();
      return note.replaceChildren(`No access to the site, so ${shown} is saved to your downloads folder. Use the assistant's own upload button to add it to the chat.`);
    }
    const tab = await assistantTab(), at = Date.now();
    if (!tab) return note.replaceChildren("Bring the assistant's tab to the front, then try again.");
    const method = await attach(tab.id, shown, await (await fetch(`data/${f.path}`)).blob());
    if (!method) return note.replaceChildren("This page has no place for a file. Open its upload menu and try again, or use Save file.");
    const id = await record(asText ? `${method} as .txt` : method, null);
    await begin("attach", at); said();
    const answer = (ok) => async () => {
      await store.change("UPDATE attachments SET confirmed = ? WHERE id = ?", ok, id);
      note.replaceChildren(ok ? `Attached${asText ? ` as ${shown}. The notes say so` : ""}.` : plain && !asText ? `If the assistant refuses ${type} files, try Attach as .txt. Otherwise use Save file, then the assistant's own upload button.` : "Use Save file, then the assistant's own upload button.");
    };
    note.replaceChildren(`Does ${asText ? shown : "the file"} appear in the assistant? `, button("Yes", answer(true)), " ", button("No", answer(false)));
  };
  return h("div", { className: "file" }, h("span", { className: "name" }, f.name), h("span", { className: "dim" }, ` · ${size(f.size)}`), h("div", { className: "buttons" },
    button("Attach", put(false), { className: "main", title: "Puts the file into the chat in the tab in front. You still send the message yourself." }),
    plain && button("Attach as .txt", put(true), { title: `For an assistant that refuses ${type} files: attaches the same content as ${name}.txt, and says so in the notes` }),
    button("Save file", async () => {
      await saveFile(f, name);
      await record("save", null);
      note.replaceChildren("Saved to your downloads folder. Use the assistant's own upload button to add it to the chat.");
    }, { title: "Saves the file to your downloads folder, so that you can upload it by hand" })), note);
}

function preview(f) {
  const url = URL.createObjectURL(new Blob([f.image], { type: f.type })), free = () => URL.revokeObjectURL(url);
  return h("img", { className: "preview", alt: f.name, onload: free, onerror: free, src: url });
}

async function savedFiles(attemptId, redraw) {
  const rows = await store.all("SELECT id, name, type, octet_length(data)::INTEGER AS size, CASE WHEN type LIKE 'image/%' THEN data END AS image, CASE WHEN name LIKE 'recording-%.txt' THEN data END AS text FROM files WHERE attempt_id = ? AND name NOT LIKE ? ORDER BY added_at", attemptId, `${mock.PREFIX}%`);
  const recordings = recorder.groups(rows), grouped = new Set(recordings.flatMap((g) => g.ids));
  return [...recordings.map((g) => h("details", { className: "file recording" }, h("summary", {}, h("span", { className: "name" }, `Recording ${g.n}`), h("span", { className: "dim" }, ` · ${g.pictures.length} ${g.pictures.length === 1 ? "picture" : "pictures"}`)),
    g.log && h("pre", { className: "log" }, new TextDecoder().decode(g.log.text)), g.pictures.length > 0 && h("div", { className: "frames" }, g.pictures.map((f) => h("figure", {}, preview(f), h("figcaption", { className: "dim" }, f.name)))),
    redraw && button("Remove recording", async () => { for (const id of g.ids) await store.change("DELETE FROM files WHERE id = ?", id); await redraw(); }, { className: "quiet" }))),
  ...rows.filter((f) => !grouped.has(f.id)).map((f) => h("div", { className: "file" }, h("span", { className: "name" }, f.name), h("span", { className: "dim" }, ` · ${size(f.size)} `), f.image && preview(f), redraw && button("Remove", async () => { await store.change("DELETE FROM files WHERE id = ?", f.id); await redraw(); })))];
}

/** What each score means in this step, from the rows of its scoring table. The rubric describes 1, 3 and 5; 2 and 4 lie between. */
function meanings(scoring) {
  const rows = Object.fromEntries([...scoring.matchAll(/^\|\s*([1-5])\s*\|\s*(.+?)\s*\|\s*$/gm)].map((m) => [m[1], m[2].replace(/[*`]/g, "")]));
  return (n) => rows[n] ?? (rows[n - 1] && rows[n + 1] ? `Between ${n - 1} and ${n + 1}: better than “${rows[n - 1]}”, but not yet “${rows[n + 1]}”.` : "");
}

/** Five buttons for a score. The choice is saved at once and can be changed. */
function scorePicker(id, name, value, save, meaning) {
  const says = h("p", { className: "meaning", id: `${id}-meaning`, role: "status" }), group = h("div", { id, className: "scores", role: "radiogroup", "aria-label": name });
  const draw = (chosen) => {
    group.replaceChildren(...[1, 2, 3, 4, 5].map((n) => h("button", { type: "button", role: "radio", "aria-checked": String(n === chosen), title: meaning(n), onclick: act(async () => { await save(n); draw(n); await drawBar(); say("Score saved."); }) }, String(n))));
    says.replaceChildren(...(chosen ? [h("strong", {}, `${chosen} / 5`), meaning(chosen) && ` · ${meaning(chosen)}`] : [h("span", { className: "dim" }, "No score yet. Choose one: it is saved at once, and you can change it.")]).filter(Boolean));
  };
  draw(value);
  return h("div", {}, h("span", { className: "label" }, name), group, h("div", { className: "scale", "aria-hidden": "true" }, h("span", {}, "weakest"), h("span", {}, "strongest")), says);
}

async function resultView(t, s, a, attempts, scored) {
  const complete = attempts.filter((x) => x.status === "complete");
  const [final] = await store.all("SELECT score FROM final_scores WHERE session_id = ? AND step = ? AND sub = ?", session.id, t.step, s.sub);
  const meaning = meanings(t.scoring);
  const again = button("Another attempt", async () => {
    await store.change("INSERT INTO attempts (id, session_id, step, sub, number, status, start_url, started_at) VALUES (?, ?, ?, ?, ?, 'open', ?, ?::TIMESTAMP)", store.newId(), session.id, t.step, s.sub, attempts.at(-1).number + 1, (await assistantTab())?.url ?? null, store.now());
    await show(testView, t, s);
  });
  const open = attempts.some((x) => x.status === "open");
  const repeat = !open && h("div", { className: "choice" }, again, hint(a.status === "complete" ? "Answers vary between runs. Repeat an important test in a new chat; with two or more attempts, you set the final score yourself."
    : "Starts this sub-test again with an empty record. This one is kept."));
  const saved = [a.reply && [h("h3", {}, s.evidence ? "What you saw" : "Reply"), replyBox(a.reply)],
    h("p", {}, h("strong", {}, "Chat: "), a.final_url ? link(a.final_url) : "no URL"), await chatList(a.id), await timing.times(a.id), a.notes && h("p", {}, h("strong", {}, "Notes: "), a.notes), await savedFiles(a.id)];
  if (s.checklist.length) saved.unshift(await checks.finished(s.checklist, a.id));
  const captures = await captureList(a.id);
  if (captures.length) saved.push(h("h3", {}, "What reached the mock server"), hint("Measured by the mock tool server during the test. Compare it with the scoring table."), captures);
  // the comment of an attempt that could not run can still change; Blocked keeps one
  const comment = h("textarea", { id: "comment", value: a.reason ?? "", placeholder: "For example: uploads are switched off", onchange: act(async () => {
    const text = comment.value.trim();
    if (!text && a.status === "blocked") { comment.value = a.reason; throw new Error("Blocked needs a comment"); }
    await store.change("UPDATE attempts SET reason = ? WHERE id = ?", text || null, a.id); a.reason = text || null;
    say("Comment saved.");
  }) });
  if (a.status !== "complete") return [h("div", { className: a.status === "na" ? "info" : "note stop" }, h("strong", {}, a.status === "na" ? "Marked N/A" : "Blocked"),
      a.status === "na" ? "This sub-test is left out of the score and counts as finished." : "This sub-test stays unfinished, and its step has no score, until an attempt is completed."),
    h("div", { className: "card" }, field("Comment", comment, a.status === "na" ? "Why the sub-test does not apply. It goes into the report. Changes are saved when you leave the box." : "What prevented the test. It goes into the report. Changes are saved when you leave the box.")),
    h("div", { className: "card" }, h("h2", {}, "What was recorded"), saved), repeat && h("div", { className: "card" }, repeat)];
  const step = section("assess"), j = await judge.settings();
  return [step(1, "Read the record", "What you saved in phase 1. It can no longer change.", saved),
    step(2, "Compare with the answer key", "The expected result, for you only. Never show it to the assistant.",
      s.key.length ? s.key.map((k) => h("div", { className: "key" }, h("span", { className: "dim" }, k.name), k.markdown ? render(k.text) : h("pre", {}, k.text))) : h("p", {}, "This test has no answer key.")),
    step(3, "Give your score", "Find the row of the table that fits best. The rubric describes 1, 3 and 5: use 2 and 4 for results between two rows.", render(t.scoring),
      scorePicker("score", attempts.length > 1 ? `Score of attempt ${a.number}` : "Your score", a.score, async (n) => { await store.change("UPDATE attempts SET score = ? WHERE id = ?", n, a.id); await scored(); }, meaning),
      complete.length > 1 && [h("hr"), hint(`This sub-test has ${complete.length} completed attempts (${complete.map((x) => `${x.number}: ${x.score ?? "no score"}`).join(", ")}). Decide which score stands for all of them.`),
        scorePicker("final", "Final score of this sub-test", final?.score, async (n) => { await store.change("INSERT INTO final_scores VALUES (?, ?, ?, ?) ON CONFLICT DO UPDATE SET score = excluded.score", session.id, t.step, s.sub, n); await scored(); }, meaning)],
      h("details", { id: "second", open: !!(j.url && j.model) }, h("summary", {}, "Second opinion (optional)"), await recommendation(t, s, a)),
      repeat && [h("hr"), repeat])];
}

// ---------------------------------------------------------------- start

try {
  const response = await fetch("data/tests.json").catch(() => null);
  if (!response?.ok) throw new Error("The test data is missing. Run \"npm run build\" in the extension directory, then reload the extension.");
  tests = await response.json();
  await store.open();
  suggest.install({ where: () => here, codes: () => order().map(([t, s]) => `${t.step}${s.sub}`), download, say });
  new ResizeObserver(() => document.documentElement.style.setProperty("--bar", `${bar.offsetHeight}px`)).observe(bar);       // the phase of a sub-test sticks below the bar
  navigator.storage.persist();
  await show(sessionsView);
} catch (e) {
  console.error(e);
  main.replaceChildren(h("h1", {}, "Assistant evaluation"), h("div", { className: "note stop", id: "fatal" }, h("strong", {}, "The panel cannot open"), e instanceof store.LockedError ? "The panel is already open in another window. Close it there, then open it again here." : e.message));
}
