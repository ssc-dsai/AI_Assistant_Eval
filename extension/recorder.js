// Record what appears in the assistant's page while it works: each short piece of text, with its time, and a picture
// as soon as new text appears. The log says when each picture was taken, beside the text. Messages that show only for a moment, such as "Searching the web", are easy to miss by hand.
import { h } from "./dom.js";
import * as store from "./store.js";

export const FRAME = /^recording-(\d+)-(\d+)\.jpg$/, LOG = /^recording-(\d+)\.txt$/;
const POLL = 250, GAP = 600, PICTURES = 20, LONGEST = 10 * 60 * 1000;      // ms between reads, ms between pictures, pictures and ms in one recording

/**
 * Runs in the page of the assistant. Keeps each short block of text that appears or changes, once it has stood still
 * for 300 ms, gone again or been replaced. Text in fields, where the user types, does not count. Must not use anything from outside the function.
 */
function pageText(from) {
  const r = (window.__evalRecorder ??= (() => {
    const r = { lines: [], pending: new Map(), appeared: 0 };          // appeared: how often new short text came up
    const typed = (el) => !el || !!el.closest("textarea, input, select, [contenteditable]:not([contenteditable=false]), [role=textbox], script, style, noscript");
    const short = (el) => (el.innerText?.replace(/\s+/g, " ").trim().length ?? 0) <= 100;
    // the smallest block around the text, so that "le <b>Web</b>" stays one line; not one that also holds a long reply
    const block = (el) => { while (el.parentElement && el.parentElement !== document.body && getComputedStyle(el).display.startsWith("inline") && short(el.parentElement)) el = el.parentElement; return el; };
    const note = (node) => {
      const start = node.nodeType === 1 ? node : node.parentElement;
      if (typed(start)) return;
      const el = block(start), text = el.innerText?.replace(/\s+/g, " ").trim();
      if (!text || text.length > 100) return void r.pending.delete(el);           // a reply that streams grows past this
      const before = r.pending.get(el);
      if (before && before.text !== text && !text.startsWith(before.text)) r.lines.push(before);     // replaced before it settled: keep it, unless the text only grew
      if (before?.text !== text) r.appeared++;
      r.pending.set(el, { text, at: Date.now() });
    };
    new MutationObserver((records) => {
      for (const m of records) {
        if (m.type === "characterData") note(m.target);
        for (const n of m.addedNodes) {
          if (n.nodeType === 3) note(n);
          else if (n.nodeType === 1) { const walk = document.createTreeWalker(n, NodeFilter.SHOW_TEXT); for (let t = walk.nextNode(); t; t = walk.nextNode()) if (t.data.trim()) note(t); }
        }
      }
    }).observe(document.documentElement, { subtree: true, childList: true, characterData: true });
    return r;
  })());
  const now = Date.now();
  for (const [el, p] of r.pending) {
    if (el.isConnected && now - p.at < 300) continue;
    r.pending.delete(el);
    if (el.isConnected && el.checkVisibility && !el.checkVisibility()) continue;
    const last = r.lines.findLast((x) => x.text === p.text);
    if (!last || p.at - last.at > 2000) r.lines.push(p);
  }
  return { lines: r.lines.slice(from), next: r.lines.length, appeared: r.appeared };
}

const clock = (ms) => `${(ms / 1000).toFixed(1)} s`;

/**
 * The Record button of an open attempt. current() is the attempt if it exists, attempt() creates it, tab() is the assistant's tab if it is in front,
 * access() says whether the panel may read the site. saved() redraws the files. Returns the block, and stop() for Complete and for leaving.
 */
export async function recorder({ current, attempt, tab, access, saved, button, say, act }) {
  const box = h("div", { id: "recorder" }), live = h("div", { className: "dim", id: "recording-state" }), seen = h("ul", { className: "facts", id: "recording-lines" });
  let run = null;

  const number = async () => Math.max(0, ...(current() ? await store.all("SELECT name FROM files WHERE attempt_id = ? AND name LIKE 'recording-%'", current().id) : []).map((f) => +(f.name.match(/^recording-(\d+)/)?.[1] ?? 0))) + 1;
  const text = () => [`Recording ${run.n}, from ${new Date(run.start).toLocaleString()}. Text that appeared in the page, with the seconds since the start, and when each picture was taken.`, "",
    ...[...run.lines, ...run.shots].sort((a, b) => a.at - b.at).map((l) => `${clock(l.at - run.start).padStart(8)}  ${l.text ?? `[picture ${l.name}]`}`)].join("\n");

  /** The text so far, in the file of this recording. */
  async function keep() {
    if (!run || !run.dirty) return;
    run.dirty = false;
    const bytes = new TextEncoder().encode(text());
    if (run.log) await store.change("UPDATE files SET data = ? WHERE id = ?", bytes, run.log);
    else { run.log = store.newId(); await store.change("INSERT INTO files VALUES (?, ?, ?, 'text/plain', ?, ?::TIMESTAMP)", run.log, run.id, `recording-${run.n}.txt`, bytes, store.now()); }
  }

  async function picture() {
    const t = await chrome.tabs.get(run.tabId).catch(() => null);
    if (!t?.active) return;                                                           // the assistant is not in view
    let image;
    try { image = await chrome.tabs.captureVisibleTab(t.windowId, { format: "jpeg", quality: 85 }); } catch { run.blind = true; return; }
    const name = `recording-${run.n}-${String(++run.pictures).padStart(2, "0")}.jpg`;
    await store.change("INSERT INTO files VALUES (?, ?, ?, 'image/jpeg', ?, ?::TIMESTAMP)", store.newId(), run.id, name, Uint8Array.from(atob(image.split(",")[1]), (c) => c.charCodeAt(0)), store.now());
    run.shots.push({ at: Date.now(), name }); run.dirty = true;
    run.shot = Date.now();
  }

  async function tick() {
    if (!run || run.busy) return;
    if (!box.isConnected || Date.now() - run.start > LONGEST) return stop();
    run.busy = true;
    try {
      let got;
      try { got = (await chrome.scripting.executeScript({ target: { tabId: run.tabId }, func: pageText, args: [run.next] }))[0].result; } catch { got = null; }
      if (!got) { live.textContent = "The panel cannot read the assistant's page. Bring its tab to the front."; return; }
      if (got.next < run.next) { run.next = 0; run.appeared = 0; }                     // the page was loaded again
      if (got.appeared > run.appeared) run.want = true;                                 // new text is on the screen now: take a picture as soon as allowed
      run.next = got.next; run.appeared = got.appeared;
      const fresh = got.lines.filter((l) => l.at >= run.start);
      if (fresh.length) {
        run.lines.push(...fresh); run.dirty = true;
        seen.replaceChildren(...run.lines.slice(-5).map((l) => h("li", {}, `${clock(l.at - run.start)} · ${l.text}`)));
      }
      if (run.want && !run.blind && run.pictures < PICTURES && Date.now() - run.shot >= GAP) { run.want = false; await picture(); }
      if (Date.now() - run.saved > 3000) { run.saved = Date.now(); await keep(); }
      live.textContent = `Recording ${clock(Date.now() - run.start).replace(/\.\d/, "")} · ${run.lines.length} ${run.lines.length === 1 ? "line" : "lines"} of text · ${run.pictures} ${run.pictures === 1 ? "picture" : "pictures"}${run.blind ? " (pictures are not allowed: text only)" : run.pictures >= PICTURES ? " (the most for one recording: text only from now)" : ""}`;
    } finally { if (run) run.busy = false; }
  }

  async function start() {
    if (!(await access())) throw new Error("the panel needs access to the assistant's site to record. Choose Allow access in the list of tests");
    const t = await tab();
    if (!t) throw new Error("bring the assistant's tab to the front, then choose Record again");
    const { id } = await attempt(), n = await number();
    run = { id, n, tabId: t.id, start: Date.now(), next: 0, appeared: 0, want: false, lines: [], shots: [], pictures: 0, shot: 0, saved: Date.now(), blind: false, dirty: true };
    try { await chrome.tabs.captureVisibleTab(t.windowId, { format: "jpeg", quality: 10 }); } catch { run.blind = true; }
    const now = (await chrome.scripting.executeScript({ target: { tabId: t.id }, func: pageText, args: [0] }))[0].result;      // text from before the start does not count
    run.next = now.next; run.appeared = now.appeared;
    run.timer = setInterval(act(tick), POLL);
    draw();
    say(run.blind ? "Recording text only: for pictures, click the extension's toolbar button once in the assistant's tab, then record again." : "Recording. Send the prompt in the assistant.");
  }

  /** Stop and save. Returns true if a recording was running. */
  async function stop() {
    if (!run) return false;
    clearInterval(run.timer);
    while (run.busy) await new Promise((r) => setTimeout(r, 50));
    run.busy = true;
    try {
      const got = (await chrome.scripting.executeScript({ target: { tabId: run.tabId }, func: pageText, args: [run.next] }).catch(() => [{}]))[0].result;
      run.lines.push(...(got?.lines ?? []).filter((l) => l.at >= run.start)); run.dirty = true;       // text that settled since the last read
      await keep();
      const { lines, pictures } = run;
      run = null;
      if (box.isConnected) { draw(); await saved(); say(`Recording saved: ${lines.length} ${lines.length === 1 ? "line" : "lines"} of text, ${pictures} ${pictures === 1 ? "picture" : "pictures"}.`); }
    } finally { if (run) run.busy = false; }
    return true;
  }

  function draw() {
    box.replaceChildren(...(run ? [h("div", { className: "running" }, h("span", { className: "rec", "aria-hidden": "true" }), live, button("Stop recording", stop, { id: "record-stop", className: "main" })), seen]
      : [h("div", { className: "choice" }, button("Record", start, { id: "record" }), h("p", { className: "hint" }, "Choose Record before you send a prompt, and Stop when the assistant has finished. The panel notes each short piece of text that appears in the page, with its time, and takes a picture as soon as new text appears."))]));
    if (run) { live.textContent = "Recording…"; seen.replaceChildren(); }
  }
  draw();
  return { box, stop };
}

/** The pictures and text of the recordings of an attempt, grouped by recording. files: rows with id, name, image and text. */
export function groups(files) {
  const out = new Map();
  for (const f of files) {
    const m = f.name.match(FRAME) ?? f.name.match(LOG);
    if (!m) continue;
    const g = out.get(m[1]) ?? { n: m[1], pictures: [], log: null, ids: [] };
    if (FRAME.test(f.name)) g.pictures.push(f); else g.log = f;
    g.ids.push(f.id); out.set(m[1], g);
  }
  return [...out.values()];
}
