// Time a run of a sub-test: from Attach, Copy prompt or Start timer until the assistant has finished.
// The end is a judgement: the page of the assistant and its requests have been quiet for a while after you sent
// something. So every time can be corrected, and the measured value is kept beside the corrected one.
import { h } from "./dom.js";
import * as store from "./store.js";

export const QUIET = 5000;               // ms without a change before the run counts as finished

/**
 * Runs in the page of the assistant. Notes the last change of the page and the last thing the user did there.
 * Text that the user types is not a change. Must not use anything from outside the function.
 */
function pageWatch() {
  const s = (window.__evalTimer ??= (() => {
    const s = { change: 0, input: 0, changeAtInput: 0, prevInput: 0 };
    const typed = (node) => !!(node.nodeType === 1 ? node : node.parentElement)?.closest?.("textarea, input, [contenteditable]:not([contenteditable=false]), [role=textbox]");
    new MutationObserver((records) => { if (records.some((r) => !typed(r.target))) s.change = Date.now(); }).observe(document.documentElement, { subtree: true, childList: true, characterData: true });
    const acted = (e) => {
      if (!e.isTrusted || (e.type === "keydown" && (e.key !== "Enter" || e.shiftKey))) return;
      s.prevInput = s.input; s.changeAtInput = s.change; s.input = Date.now();
    };
    addEventListener("keydown", acted, true); addEventListener("pointerdown", acted, true);
    return s;
  })());
  return { ...s, animations: document.getAnimations().filter((a) => a.playState === "running").length };
}

/** Requests of a tab that send something (not GET) and are still open, such as a reply that streams. Needs access to the site. */
function network(tabId) {
  const open = new Set(), state = { open: () => open.size, last: 0, stop() {} };
  if (!chrome.webRequest) return state;
  const began = (d) => { if (d.method !== "GET") open.add(d.requestId); }, ended = (d) => { if (open.delete(d.requestId)) state.last = Date.now(); };
  const filter = { urls: ["<all_urls>"], tabId, types: ["xmlhttprequest", "other"] };
  chrome.webRequest.onBeforeRequest.addListener(began, filter);
  chrome.webRequest.onCompleted.addListener(ended, filter); chrome.webRequest.onErrorOccurred.addListener(ended, filter);
  state.stop = () => { chrome.webRequest.onBeforeRequest.removeListener(began); chrome.webRequest.onCompleted.removeListener(ended); chrome.webRequest.onErrorOccurred.removeListener(ended); };
  return state;
}

/**
 * Has the run finished? p is the state of the page, floor the time before which nothing counts.
 * Returns the time of the last change and of the user's last action, or null while the assistant may still work.
 */
export function verdict(p, net, floor, base, now, quiet = QUIET) {
  const last = Math.max(p.change, net.last);
  if (p.input < floor || last <= p.input) return null;                         // nothing sent yet, or no answer yet
  if (net.open() > 0 || p.animations > base || now - last < quiet) return null;
  return { end: last, sent: p.input };
}

const stamp = (ms) => (ms ? new Date(ms).toISOString().replace("Z", "") : null);
export const span = (seconds) => (seconds < 60 ? `${seconds.toFixed(1)} s` : `${Math.floor(seconds / 60)} min ${String(Math.round(seconds % 60)).padStart(2, "0")} s`);
const FIELDS = "id, started_by, stopped_by, seconds, corrected, epoch_ms(started_at)::DOUBLE AS start, ended_at IS NULL AS running, (epoch_ms(ended_at) - epoch_ms(sent_at)) / 1000.0 AS after_sent";
const HOW = { auto: "stopped by itself", paste: "stopped when you pasted the reply", manual: "stopped by you", complete: "stopped when you completed phase 1" };

/** The times of an attempt, for the record in phase 2. */
export async function times(attemptId) {
  const rows = await store.all("SELECT coalesce(corrected, seconds) AS s, corrected IS NOT NULL AS fixed FROM timings WHERE attempt_id = ? AND ended_at IS NOT NULL ORDER BY started_at", attemptId);
  return rows.length ? h("p", { id: "times" }, h("strong", {}, rows.length > 1 ? "Times: " : "Time: "), rows.map((r) => span(r.s) + (r.fixed ? " (corrected)" : "")).join(", ")) : null;
}

/**
 * The timer of an open attempt. current() is the attempt if it exists, attempt() creates it, tab() is the assistant's tab if it is in front.
 * Returns the block to show, begin(by) for Attach and Copy, pasted() for a reply that arrives, finish() for Complete, and dispose().
 */
export async function timer({ current, attempt, tab, button, say }) {
  const box = h("div", { className: "set", id: "timer" }), clock = h("strong", { className: "clock", id: "clock" }), state = h("span", { className: "dim", id: "timer-state" });
  let rows = [], run = null, ticking = null, busy = false;

  const load = async () => { rows = current() ? await store.all(`SELECT ${FIELDS} FROM timings WHERE attempt_id = ? ORDER BY started_at`, current().id) : []; };
  /** Read the page of the assistant. Null if the panel cannot see it. */
  async function poll() {
    if (!run.tabId) { const t = await tab().catch(() => null); if (t) { run.tabId = t.id; run.net = network(t.id); } }
    if (!run.tabId) return null;
    try { return (await chrome.scripting.executeScript({ target: { tabId: run.tabId }, func: pageWatch }))[0].result; } catch { return null; }
  }
  function follow(row, floor = row.start) {
    run = { id: row.id, start: row.start, floor, base: Infinity, net: { open: () => 0, last: 0, stop() {} } };
    clearInterval(ticking); ticking = setInterval(tick, 1000);
  }
  function drop() { clearInterval(ticking); run?.net.stop(); run = null; }

  async function tick() {
    if (!run || busy) return;
    if (!box.isConnected) return drop();
    busy = true;
    try {
      const p = await poll(), now = Date.now();
      if (!run) return;
      clock.textContent = span((now - run.start) / 1000).replace(/\.\d/, "");
      if (!p) return void (state.textContent = "The panel cannot see the assistant's tab. Choose Stop when the reply is complete.");
      const sent = p.input >= run.floor;
      if (!sent) run.base = Math.min(run.base, p.animations);
      state.textContent = sent ? "The assistant is working. The timer stops by itself." : "Waiting for you to send the prompt.";
      const v = verdict(p, run.net, run.floor, run.base, now);
      if (v) await stop("auto", v.end, v.sent);
    } catch (e) { console.error(e); } finally { busy = false; }
  }

  async function stop(by, end, sent, silent = false) {
    const { id, start } = run;
    drop();
    await store.change("UPDATE timings SET ended_at = ?::TIMESTAMP, sent_at = ?::TIMESTAMP, seconds = ?, stopped_by = ? WHERE id = ?", stamp(end), stamp(sent >= start ? sent : null), Math.max(0, (end - start) / 1000), by, id);
    await load(); draw();
    if (!silent) say(`Timer stopped: ${span(Math.max(0, (end - start) / 1000))}.`);
  }

  async function begin(by, at = Date.now()) {
    if (run) return;
    const id = store.newId();
    await store.change("INSERT INTO timings (id, attempt_id, started_by, started_at) VALUES (?, ?, ?, ?::TIMESTAMP)", id, (await attempt()).id, by, stamp(at));
    if (run) return void (await store.change("DELETE FROM timings WHERE id = ?", id));      // two clicks at once
    follow({ id, start: at });
    await poll();                                                                             // puts the watcher into the page now
    await load(); draw(); tick();
  }

  /** A reply arrives in the panel, so the assistant has finished. If you copied it with a click, the run ended before that click. */
  async function pasted() {
    if (!run) return;
    const p = await poll(), start = run.floor;
    if (!p) return stop("paste", Date.now(), null, true);
    if (p.prevInput >= start && p.changeAtInput > p.prevInput) return stop("paste", p.changeAtInput, p.prevInput, true);
    return stop("paste", p.change > start ? p.change : Date.now(), p.input, true);
  }

  /** For Complete. A run in which nothing was sent is not a run. */
  async function finish() {
    if (!run) return;
    const p = await poll(), id = run.id;
    if (!p) return stop("complete", Date.now(), null, true);
    if (p.input >= run.floor && p.change > p.input) return stop("complete", p.change, p.input, true);
    drop();
    await store.change("DELETE FROM timings WHERE id = ?", id);
  }

  function draw() {
    const done = rows.filter((r) => !r.running), last = done.at(-1);
    const row = (r, i) => {
      const seconds = h("input", { type: "number", className: "secs", min: "0", step: "0.1", value: (r.corrected ?? r.seconds).toFixed(1), "aria-label": `Seconds of run ${i + 1}`, onchange: async () => {
        const n = Number(seconds.value), same = !seconds.value.trim() || !(n >= 0) || Math.abs(n - r.seconds) < 0.05;
        await store.change("UPDATE timings SET corrected = ? WHERE id = ?", same ? null : n, r.id);
        await load(); draw(); say(same ? "The measured time counts." : "Corrected time saved.");
      } });
      return h("div", { className: "run" }, h("div", {}, h("strong", {}, done.length > 1 ? `Run ${i + 1}: ` : "", span(r.corrected ?? r.seconds)),
        h("span", { className: "dim" }, r.corrected === null ? "" : ` · measured ${span(r.seconds)}`, ` · ${HOW[r.stopped_by] ?? "stopped"}`, r.after_sent === null ? "" : ` · ${span(r.after_sent)} after your last click or Enter in the assistant`)),
        h("div", { className: "buttons" }, h("label", { className: "secs" }, "Count ", seconds, " s"),
          r === last && !run && button("Keep timing", async () => {
            await store.change("UPDATE timings SET ended_at = NULL, sent_at = NULL, seconds = NULL, corrected = NULL, stopped_by = NULL WHERE id = ?", r.id);
            follow(r, Date.now()); await load(); draw(); tick();
          }, { className: "quiet", title: "The assistant had not finished: let the timer of this run go on" }),
          button("Remove", async () => { await store.change("DELETE FROM timings WHERE id = ?", r.id); await load(); draw(); }, { className: "quiet" })));
    };
    box.replaceChildren(h("h3", {}, "Time"),
      run ? h("div", { className: "running" }, clock, state, button("Stop", async () => { const p = await poll(); await stop("manual", Date.now(), p?.input); }, { id: "timer-stop" }))
        : h("div", { className: "choice" }, button(done.length ? "Time another run" : "Start timer", () => begin("manual"), { id: "timer-start" }),
          !done.length && h("p", { className: "hint" }, "Starts by itself when you attach a file or copy a prompt. Stops when the assistant's page has been quiet for 5 seconds after you sent the prompt.")),
      ...(done.length > 3 ? [h("details", {}, h("summary", {}, `${done.length} timed runs`), done.map(row))] : done.map(row)));
  }

  await load();
  const open = rows.find((r) => r.running);
  if (open) follow(open);                                   // a run that was going on when the panel closed
  draw(); if (open) tick();
  return { box, begin, pasted, finish, dispose: drop };
}
