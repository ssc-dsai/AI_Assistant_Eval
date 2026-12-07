import { attach } from "./attach.js";
import { h, link } from "./dom.js";
import * as judge from "./judge.js";
import { fromClipboard, render } from "./markdown.js";
import * as store from "./store.js";

const bar = document.getElementById("bar"), main = document.getElementById("main"), status = document.getElementById("status");
let tests, session;
let leave = async () => {};              // saves what the current view holds, before another view replaces it

const say = (text, bad = false) => { status.textContent = text; status.className = bad ? "bad" : ""; };
const base = (path) => path.split("/").pop();
const size = (n) => (n < 1e6 ? `${Math.max(1, Math.round(n / 1000))} KB` : `${(n / 1e6).toFixed(1)} MB`);

/** An event handler that shows errors instead of losing them. */
const act = (fn) => async (event) => {
  try { await fn(event); } catch (e) { console.error(e); say(`Error: ${e.message}`, true); }
};
const button = (text, fn, props = {}) => h("button", { type: "button", onclick: act(fn), ...props }, text);

async function show(view, ...args) {
  await leave();
  leave = async () => {};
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
    return score ? { text: `${score} / 5`, done: true } : { text: complete.length > 1 ? "needs final score" : "needs score" };
  }
  if (finished.length) return finished.at(-1).status === "na" ? { text: "N/A", done: true } : { text: "blocked" };
  return { text: attempts.length ? "started" : "", open: !attempts.length };
}

/** The state of every sub-test of the session, as a function of step and sub-test. */
async function states() {
  const attempts = await store.all("SELECT step, sub, number, status, score FROM attempts WHERE session_id = ? ORDER BY number", session.id);
  const finals = await store.all("SELECT * FROM final_scores WHERE session_id = ?", session.id);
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

/** The sub-test that was open last in a session, as [step, sub-test]. */
async function position(sessionId) {
  const saved = await store.getMeta(`position:${sessionId}`);
  return order().find(([t, s]) => `${t.step}${s.sub}` === saved);
}

async function drawBar() {
  if (!session) return bar.replaceChildren();
  const state = await states();
  const pending = (await store.getMeta("last_change")) !== (await store.getMeta("exported_change"));
  bar.replaceChildren(h("strong", {}, session.assistant), h("span", { className: "buttons" },
    button("Save and pause", async () => { await leave(); session = null; await show(sessionsView); say("Everything is saved. You can close the panel and resume later."); }),
    button(pending ? "Export •" : "Export", exportAll, { id: "export", className: pending ? "main" : "", title: pending ? "There are results that you have not exported" : "All results are exported" })),
    gauge(order().map((x) => state(...x)), { id: "gauge" }));
}

async function exportAll() {
  await leave();
  const { bytes, lastChange } = await store.snapshot();
  const url = URL.createObjectURL(new Blob([bytes], { type: "application/octet-stream" }));
  const id = await chrome.downloads.download({ url, filename: `assistant-eval-${store.now().slice(0, 19).replace(/[-:]/g, "").replace("T", "-")}.duckdb` });
  const state = await new Promise((resolve) => {
    const check = async () => {
      const [d] = await chrome.downloads.search({ id });
      if (d && d.state !== "in_progress") { chrome.downloads.onChanged.removeListener(check); resolve(d); }
    };
    chrome.downloads.onChanged.addListener(check);
    check();
  });
  URL.revokeObjectURL(url);
  if (state.state !== "complete") throw new Error(`the export was not saved (${state.error})`);
  await store.setMeta("exported_change", lastChange);
  await drawBar();
  say(`Exported all sessions to ${state.filename}`);
}

// ---------------------------------------------------------------- sessions

async function sessionsView() {
  const lastId = await store.getMeta("last_session");
  const rows = await store.all("SELECT s.*, (SELECT count(*)::INTEGER FROM attempts a WHERE a.session_id = s.id AND a.status <> 'open') AS finished FROM sessions s ORDER BY started_at DESC");
  const last = rows.find((s) => s.id === lastId), at = last && (await position(last.id));
  const field = (text, name, props = {}) => h("label", {}, text, h("input", { name, autocomplete: "off", ...props }));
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
  }) }, field("Assistant", "assistant", { required: true, placeholder: "Name of the product" }), field("Web address", "site", { type: "url", required: true, placeholder: "https://…" }),
    field("Version or model", "version"), field("Evaluator", "evaluator"),
    h("p", { className: "dim" }, "The browser will ask for access to this site. The panel uses it to attach files and to record the URL of each chat."),
    h("button", { className: "main" }, "Start session"));
  return [h("h1", {}, "Assistant evaluation"),
    at && h("button", { type: "button", id: "resume", className: "row main", onclick: act(() => { session = last; return show(testView, ...at); }) }, h("span", {}, h("strong", {}, `Resume ${last.assistant}`), h("br"), label(...at))),
    rows.length > 0 && [h("h2", {}, "All sessions"), rows.map((s) => h("button", { type: "button", className: "row", onclick: act(() => { session = s; return show(listView); }) },
      h("span", {}, h("strong", {}, s.assistant), h("br"), h("span", { className: "dim" }, [s.version, s.evaluator, new Date(s.started_at).toLocaleDateString()].filter(Boolean).join(" · "))), h("span", { className: "dim" }, `${s.finished} finished`)))],
    h("h2", {}, "New session"), form,
    h("h2", {}, "Scoring help"), await judgeSummary(), button("Model settings", () => show(settingsView, () => show(sessionsView)), { id: "settings" })];
}

// ---------------------------------------------------------------- scoring help

async function judgeSummary() {
  const j = await judge.settings();
  return h("p", { className: "dim" }, j.url && j.model ? `${j.model} at ${new URL(j.url).host} can recommend scores.` : "A model can recommend a score and explain it. Set it up first.");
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
      tell(`Connected: ${f.model.trim()} answered in ${r.seconds.toFixed(1)} s.${r.json ? "" : " It did not follow the request for JSON, so recommendations may fail."}`, r.json ? "good" : "bad");
    } catch (e) { tell(`Not connected: ${e.message}`, "bad"); } finally { test.disabled = false; }
  }, { id: "test" });
  const form = h("form", { oninput: () => { run++; result.textContent = ""; }, onsubmit: act(async (e) => {
    e.preventDefault();
    const f = Object.fromEntries(new FormData(form)), url = judge.checkUrl(f.url);
    if (!(await askAccess(url))) throw new Error("the panel needs access to this address to reach the model");
    await judge.saveSettings({ url, model: f.model.trim(), key: f.key.trim() });
    await back();
    say("Model settings saved.");
  }) }, h("label", {}, "Address of an OpenAI-compatible endpoint", h("input", { name: "url", type: "url", required: true, value: j.url ?? "", placeholder: "https://…/v1" })),
    h("label", {}, "Model", h("input", { name: "model", required: true, autocomplete: "off", value: j.model ?? "" })),
    h("label", {}, "API key", h("input", { name: "key", type: "password", autocomplete: "off", value: j.key })),
    h("p", { className: "dim" }, "The key is kept in memory until you close the browser. It is never stored in the results or the export. Leave it empty if the endpoint needs none."),
    h("div", { className: "note" }, "When you ask for a recommendation, the reply, your notes, the answer key and the text files of that sub-test go to this address. Use an endpoint that your organization approves, and not the model you are testing."),
    h("div", { className: "buttons" }, h("button", { className: "main" }, "Save"), test, button("Cancel", back)), result);
  return [h("h1", {}, "Model settings"), form];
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
    box.replaceChildren(...[h("h2", {}, "Recommendation"), r && [h("p", {}, h("strong", { id: "advice" }, r.score ? `Suggests ${r.score} / 5` : "No score: not enough evidence"), h("span", { className: "dim" }, ` · confidence ${r.confidence} · ${r.model}`)),
      h("p", {}, r.explanation),
      r.findings.length > 0 && h("ul", { className: "findings" }, r.findings.map((f) => h("li", {}, h("strong", { className: { met: "good", "not met": "bad" }[f.verdict] ?? "dim" }, f.verdict), ` ${f.requirement}`, f.comment && h("div", { className: "dim" }, f.comment),
        f.quote && h("blockquote", {}, f.quote), !f.quote_found && h("div", { className: "bad" }, "This quote is not in the reply.")))),
      r.check.length > 0 && [h("h3", {}, "Check by hand"), h("ul", {}, r.check.map((c) => h("li", {}, c)))]],
    h("div", { className: "buttons" }, ready && ask, button(ready ? "Settings" : "Set up a model", () => show(settingsView, () => show(testView, t, s, a.number)))),
    h("p", { className: "dim" }, ready ? `Sends the reply, your notes, the answer key and the text files to ${new URL(j.url).host}. Screenshots are not sent.` : "A model can recommend a score and explain it."),
    ].flat(Infinity).filter(Boolean));
  }
  await draw();
  return box;
}

/** The reply as the assistant showed it, with a switch to the exact text. */
function replyBox(text) {
  const shown = h("div", { className: "formatted", id: "formatted" }, render(text, undefined, true)), source = h("textarea", { className: "reply", id: "reply", readOnly: true, value: text, hidden: true });
  const toggle = button("Show source", () => { source.hidden = !source.hidden; shown.hidden = !source.hidden; toggle.textContent = source.hidden ? "Show source" : "Show formatted"; });
  return [shown, source, toggle];
}

// ---------------------------------------------------------------- list of tests

async function listView() {
  const access = await hasAccess(), at = await position(session.id), state = await states();
  const domains = [...new Set(tests.steps.map((t) => t.domain))];
  await store.setMeta("last_session", session.id);
  return [at && button(`Resume ${label(...at)}`, () => show(testView, ...at), { className: "main", id: "resume" }),
    !access && h("div", { className: "note" }, "The panel has no access to this site, so it cannot attach files or read chat URLs. ",
      button("Allow access", async () => { await askAccess(session.site); await show(listView); })),
    domains.map((d) => h("details", { className: "domain", open: d === (at?.[0].domain ?? domains[0]) }, h("summary", {}, h("strong", {}, d), gauge(order().filter(([t]) => t.domain === d).map((x) => state(...x)))),
      tests.steps.filter((t) => t.domain === d).map((t) => [h("h2", {}, `${t.step} ${t.title}`), t.also && h("p", { className: "dim" }, `Also needed: ${t.also}`), t.subs.map((s) => {
      const o = state(t, s);
      return h("button", { type: "button", className: "row", onclick: act(() => show(testView, t, s)) }, h("span", {}, `${s.sub}. ${s.title}`, s.continues && h("span", { className: "dim" }, ` (continues ${s.continues})`)), h("span", { className: o.done ? "good" : "dim" }, o.text));
      })])))];
}

const order = () => tests.steps.flatMap((t) => t.subs.map((s) => [t, s]));

// ---------------------------------------------------------------- one sub-test

async function testView(t, s, number) {
  const attempts = await attemptsOf(t.step, s.sub);
  const a = number ? attempts.find((x) => x.number === number) : attempts.at(-1);
  const next = order()[order().findIndex(([x, y]) => x === t && y === s) + 1];
  const steps = () => h("div", { className: "buttons" }, button("← All tests", () => show(listView)), next && button("Next →", () => show(testView, ...next)));
  await store.setMeta(`position:${session.id}`, `${t.step}${s.sub}`);
  await store.setMeta("last_session", session.id);
  const common = [steps(),
    h("h1", {}, label(t, s)),
    attempts.length > 1 && h("label", {}, "Attempt ", h("select", { className: "small", onchange: act((e) => show(testView, t, s, +e.target.value)) },
      attempts.map((x) => h("option", { value: x.number, selected: x === a }, `${x.number} (${x.status === "na" ? "N/A" : x.status})`))))];
  return [common, a && a.status !== "open" ? await resultView(t, s, a, attempts) : await workView(t, s, a, attempts), h("hr"), steps()];
}

async function workView(t, s, existing, attempts) {
  let a = existing, creating, timer, dirty = false;
  const files = h("div"), warning = h("div"), converted = h("div");
  const prompts = (s.body.match(/```text/g) ?? []).length, several = prompts > 1 || s.send.length > 0 || !!s.chat;        // more than one reply to paste
  const chats = h("div");
  const reply = h("textarea", { className: "reply", id: "reply", value: a?.reply ?? "", placeholder: s.evidence ? "Describe what you saw, or paste the log, trace or reply." : several ? "Paste each reply here, one after the other. Use the assistant's own Copy button: it keeps headings and lists." : "Paste the reply here. Use the assistant's own Copy button: it keeps headings and lists." });
  const notes = h("textarea", { id: "notes", value: a?.notes ?? "" });
  const url = h("input", { id: "url", type: "url", value: a?.final_url ?? "", placeholder: "Filled in when you paste the reply" });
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
  const touch = () => { dirty = true; say("Saving…"); clearTimeout(timer); timer = setTimeout(act(save), 500); };
  leave = save;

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

  const showConverted = (plain) => converted.replaceChildren(state.converted ? h("div", { className: "note" }, "The clipboard had formatted text, so headings and lists were rebuilt as Markdown. The assistant's Copy button is more exact. ",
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
  const drawFiles = async () => files.replaceChildren(...(a ? await savedFiles(a.id, drawFiles) : []));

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
    await readUrl(); await keepChat();
  }));
  notes.addEventListener("paste", pasteFiles);
  for (const el of [reply, notes]) { el.addEventListener("input", touch); el.addEventListener("blur", act(save)); }
  url.addEventListener("input", () => { state.edited = true; if (url.value) noUrl.checked = false; touch(); });
  url.addEventListener("change", act(checkUrl));
  noUrl.addEventListener("change", () => { if (noUrl.checked) { url.value = ""; state.edited = true; } else state.edited = false; touch(); act(checkUrl)(); });

  const prompt = (text) => h("div", { className: "prompt" }, h("pre", {}, text), button("Copy prompt", async () => {
    await navigator.clipboard.writeText(text);
    const { id } = await attempt();
    await store.change("UPDATE attempts SET prompt = CASE WHEN prompt IS NULL THEN ? WHEN contains(prompt, ?) THEN prompt ELSE prompt || chr(10) || '---' || chr(10) || ? END WHERE id = ?", text, text, text, id);
    say("Prompt copied. Paste it into the assistant.");
  }, { className: "main" }));

  async function finish(newStatus, reason = null) {
    if (newStatus === "complete") {
      if (!reply.value.trim() && !notes.value.trim()) throw new Error("paste the reply or write down what you saw, or choose N/A or Blocked");
      if (!url.value || url.value === a?.start_url) await readUrl();               // some assistants assign the address late
      if (!url.value.trim() && !noUrl.checked && !s.evidence) throw new Error("enter the URL of the chat, or tick \"not available\"");
    }
    dirty = true;
    await save();
    if (newStatus === "complete") await keepChat();
    await store.change("UPDATE attempts SET status = ?, reason = ?, finished_at = ?::TIMESTAMP WHERE id = ?", newStatus, reason, store.now(), a.id);
    if (newStatus === "complete") await store.change("DELETE FROM final_scores WHERE session_id = ? AND step = ? AND sub = ?", session.id, t.step, s.sub);
    await show(testView, t, s);
    say(newStatus === "complete" ? "Reply locked. Now score it." : "Saved.");
  }
  const reason = h("input", { id: "reason", placeholder: "Reason (required for Blocked)" });

  const before = s.continues && (await attemptsOf(t.step, s.continues)).filter((x) => x.final_url).at(-1);
  const needs = await Promise.all(s.needs.map((n) => needed(n)));
  const sends = await Promise.all(s.send.map((m) => messageList(m, a, attempt)));
  await drawFiles(); await drawChats(); await checkUrl(); showConverted();
  const drop = { ondragover: (e) => e.preventDefault(), ondrop: act((e) => { e.preventDefault(); return addFiles([...e.dataTransfer.files]); }) };
  return [needs.length > 0 && h("div", { className: "note", id: "needs" }, "Do these first: ", needs),
    h("div", { className: "note", id: "chat" }, s.chat ?? (s.continues ? `Stay in the chat of test ${s.continues}.` : "Start a new chat."), before && [" ", link(before.final_url, `Open the chat of test ${s.continues}`)]),
    h("details", { open: t.about.includes("```text") }, h("summary", {}, "About this step"), render(t.about, prompt)),
    t.setup && h("details", { open: true }, h("summary", {}, "Setup"), render(t.setup, prompt)),
    fileSet("Files to load before the test", "Do not attach these to the chat.", t.step, s.setup_files), fileSet("Worksheets", "Fill them in during the test, then add them under output files.", t.step, t.worksheets),
    h("h2", {}, "Instructions"), h("p", { className: "dim" }, "Where a step says to save the reply and run a script, paste the reply below instead. Scripts run after the export."), instructions(render(s.body, prompt), s.files, (f) => inputFile(f, attempt)), sends,
    h("h2", {}, s.evidence ? "What you saw" : several ? "Replies" : "Reply"), reply, converted,
    h("label", {}, "URL of the chat", url), h("div", { className: "buttons" }, button("Use the current tab", () => readUrl(true)), h("label", { className: "check" }, noUrl, "not available")), warning, chats,
    h("label", {}, "Notes", notes),
    h("div", drop, h("h3", {}, "Screenshots and output files"), h("div", { className: "buttons" }, button("Take screenshot", screenshot, { id: "screenshot" })), h("p", { className: "dim" }, "Takes the visible part of the tab in front. You can also paste an image into the notes, or drop files here."),
      h("input", { type: "file", id: "add-files", multiple: true, onchange: act(async (e) => { await addFiles([...e.target.files]); e.target.value = ""; }) }), files),
    h("h2", {}, "Finish"), h("div", { className: "buttons" }, button("Complete", () => finish("complete"), { className: "main" })),
    reason, h("div", { className: "buttons" }, button("N/A", () => finish("na", reason.value.trim() || null)),
      button("Blocked", () => { if (!reason.value.trim()) throw new Error("give a reason for Blocked"); return finish("blocked", reason.value.trim()); }))];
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
function fileSet(title, hint, step, files) {
  if (!files.length) return null;
  const save = (list) => async () => { for (const f of list) await saveFile(f, `${step}-files/${f.name}`); say(`Saved ${list.length} file(s) to ${step}-files in your downloads folder.`); };
  return h("div", { className: "set" }, h("h3", {}, title), h("p", { className: "dim" }, hint), files.length > 1 && button(`Save all ${files.length}`, save(files), { className: "main" }),
    h("details", { open: files.length < 4 }, h("summary", {}, "Show files"), files.map((f) => h("div", { className: "file" }, `${f.name} (${size(f.size)}) `, button("Save file", save([f]))))));
}

/** Messages to send one by one. The panel remembers which ones you copied, also after a pause. */
async function messageList(m, existing, attempt) {
  const id = (i) => `${m.name}#${i + 1}`, used = new Set(existing ? (await store.all("SELECT file FROM attachments WHERE attempt_id = ? AND method = 'copy'", existing.id)).map((r) => r.file) : []);
  const next = button("", () => copy(m.messages.findIndex((_, i) => !used.has(id(i)))), { className: "main" }), rows = h("ol");
  async function copy(i) {
    await navigator.clipboard.writeText(m.messages[i].text);
    if (!used.has(id(i))) await store.change("INSERT INTO attachments VALUES (?, ?, ?, 'copy', NULL, ?::TIMESTAMP)", store.newId(), (await attempt()).id, id(i), store.now());
    used.add(id(i)); draw();
    say(`Message ${i + 1} of ${m.messages.length} copied. Paste it into the assistant.`);
  }
  function draw() {
    const i = m.messages.findIndex((_, n) => !used.has(id(n)));
    next.disabled = i < 0; next.textContent = i < 0 ? "All messages copied" : `Copy message ${i + 1} of ${m.messages.length}`;
    rows.replaceChildren(...m.messages.map((x, n) => h("li", {}, x.text.length > 160 ? `${x.text.slice(0, 160)}…` : x.text, x.about && h("div", { className: "dim" }, x.about), " ", button("Copy", () => copy(n)), used.has(id(n)) && h("span", { className: "good" }, " copied"))));
  }
  draw();
  return h("div", { className: "prompt messages" }, h("p", {}, "Messages from ", h("code", {}, m.name)), next, h("details", { open: m.messages.length < 4 }, h("summary", {}, "Show all"), rows));
}

/** The chats of an attempt, if there is more than one. */
async function chatList(attemptId) {
  const rows = await store.all("SELECT url FROM chats WHERE attempt_id = ? ORDER BY added_at", attemptId);
  return rows.length > 1 ? [h("div", { id: "chats" }, `All ${rows.length} chats of this test:`, h("ul", {}, rows.map((r) => h("li", {}, link(r.url)))))] : [];
}

function inputFile(f, attempt) {
  const note = h("div", { className: "dim" }), name = base(f.name);
  async function record(method, confirmed) {
    const id = store.newId();
    await store.change("INSERT INTO attachments VALUES (?, ?, ?, ?, ?, ?::TIMESTAMP)", id, (await attempt()).id, f.name, method, confirmed, store.now());
    return id;
  }
  return h("div", { className: "file" }, `${f.name} (${size(f.size)})`, h("div", { className: "buttons" },
    button("Attach", async () => {
      if (!(await hasAccess()) && !(await askAccess(session.site))) return note.replaceChildren("No access to the site. Use Save file.");
      const tab = await assistantTab();
      if (!tab) return note.replaceChildren("Bring the assistant's tab to the front, then try again.");
      const method = await attach(tab.id, name, await (await fetch(`data/${f.path}`)).blob());
      if (!method) return note.replaceChildren("This page has no place for a file. Open its upload menu and try again, or use Save file.");
      const id = await record(method, null);
      const answer = (ok) => async () => {
        await store.change("UPDATE attachments SET confirmed = ? WHERE id = ?", ok, id);
        note.replaceChildren(ok ? "Attached." : "Use Save file, then the assistant's own upload button.");
      };
      note.replaceChildren("Does the file appear in the assistant? ", button("Yes", answer(true)), " ", button("No", answer(false)));
    }, { className: "main" }),
    button("Save file", async () => {
      await saveFile(f, name);
      await record("save", null);
      note.replaceChildren("Saved to your downloads folder.");
    })), note);
}

function preview(f) {
  const url = URL.createObjectURL(new Blob([f.image], { type: f.type })), free = () => URL.revokeObjectURL(url);
  return h("img", { className: "preview", alt: f.name, onload: free, onerror: free, src: url });
}

async function savedFiles(attemptId, redraw) {
  const rows = await store.all("SELECT id, name, type, octet_length(data)::INTEGER AS size, CASE WHEN type LIKE 'image/%' THEN data END AS image FROM files WHERE attempt_id = ? ORDER BY added_at", attemptId);
  return rows.map((f) => h("div", { className: "file" }, `${f.name} (${size(f.size)}) `, f.image && preview(f), redraw && button("Remove", async () => { await store.change("DELETE FROM files WHERE id = ?", f.id); await redraw(); })));
}

async function resultView(t, s, a, attempts) {
  const complete = attempts.filter((x) => x.status === "complete");
  const [final] = await store.all("SELECT score FROM final_scores WHERE session_id = ? AND step = ? AND sub = ?", session.id, t.step, s.sub);
  const scoreBox = (id, label, value, save) => h("label", {}, label, " ", h("select", { id, className: "small", onchange: act(async (e) => { if (e.target.value) { await save(+e.target.value); await drawBar(); say("Score saved."); } }) },
    h("option", { value: "", disabled: !!value }, "–"), [1, 2, 3, 4, 5].map((n) => h("option", { value: n, selected: n === value }, n))));
  const again = button("Another attempt", async () => {
    await store.change("INSERT INTO attempts (id, session_id, step, sub, number, status, start_url, started_at) VALUES (?, ?, ?, ?, ?, 'open', ?, ?::TIMESTAMP)", store.newId(), session.id, t.step, s.sub, attempts.at(-1).number + 1, (await assistantTab())?.url ?? null, store.now());
    await show(testView, t, s);
  });
  const open = attempts.some((x) => x.status === "open");
  const saved = [a.reason && h("p", {}, `Reason: ${a.reason}`), a.reply && [h("h2", {}, s.evidence ? "What you saw" : "Reply"), replyBox(a.reply)],
    h("p", {}, "Chat: ", a.final_url ? link(a.final_url) : "no URL"), await chatList(a.id), a.notes && h("p", {}, `Notes: ${a.notes}`), await savedFiles(a.id)];
  if (a.status !== "complete") return [h("div", { className: "note" }, a.status === "na" ? "Marked N/A" : "Blocked"), saved, !open && again];
  return [saved, h("h2", {}, "Answer key"), s.key.length ? s.key.map((k) => h("div", { className: "key" }, h("span", { className: "dim" }, k.name), k.markdown ? render(k.text) : h("pre", {}, k.text))) : h("p", {}, "This test has no answer key."),
    h("h2", {}, "Scoring"), render(t.scoring), await recommendation(t, s, a), h("h2", {}, "Your score"), h("p", { className: "dim" }, "Use 2 and 4 for results between two rows."),
    scoreBox("score", attempts.length > 1 ? `Score of attempt ${a.number}` : "Score", a.score, (n) => store.change("UPDATE attempts SET score = ? WHERE id = ?", n, a.id)),
    complete.length > 1 && [h("p", { className: "dim" }, `Attempts: ${complete.map((x) => `${x.number}: ${x.score ?? "no score"}`).join(", ")}`),
      scoreBox("final", "Final score of this sub-test", final?.score, (n) => store.change("INSERT INTO final_scores VALUES (?, ?, ?, ?) ON CONFLICT DO UPDATE SET score = excluded.score", session.id, t.step, s.sub, n))],
    !open && h("div", { className: "buttons" }, again)];
}

// ---------------------------------------------------------------- start

try {
  const response = await fetch("data/tests.json").catch(() => null);
  if (!response?.ok) throw new Error("The test data is missing. Run \"npm run build\" in the extension directory, then reload the extension.");
  tests = await response.json();
  await store.open();
  navigator.storage.persist();
  await show(sessionsView);
} catch (e) {
  console.error(e);
  main.replaceChildren(h("div", { className: "note", id: "fatal" }, e instanceof store.LockedError ? "The panel is already open in another window. Close it there, then open it again here." : e.message));
}
