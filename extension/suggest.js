// Notes for the next version of the extension and the tests, for the maintainer. No button shows them:
//   Alt+Shift+N (Option+Shift+N on a Mac) opens a box to type a note about the view in front
//   Alt+Shift+D downloads all notes as one Markdown file
// The notes live in chrome.storage.local, never in the results database, so they are not in an export or the report.
import { h } from "./dom.js";

const KEY = "suggestions";

/** "2026-12-10 14:03", in local time. */
const stamp = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")} ${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`;

export const load = async () => (await chrome.storage.local.get(KEY))[KEY] ?? [];
const keep = (notes) => chrome.storage.local.set({ [KEY]: notes });

/** The notes as Markdown: one section for each sub-test, in the order of the tests, then the notes taken elsewhere. */
export function markdown(notes, codes) {
  const rank = (n) => { const i = n.code ? codes.indexOf(n.code) : -1; return i < 0 ? codes.length : i; };
  const sorted = [...notes].sort((a, b) => rank(a) - rank(b) || a.at.localeCompare(b.at));
  const out = [`# Suggestions for the next version (${notes.length} ${notes.length === 1 ? "note" : "notes"}, ${stamp(new Date()).slice(0, 10)})`];
  let group;
  for (const n of sorted) {
    const g = rank(n) < codes.length ? `${n.code} ${n.title}` : "General";
    if (g !== group) out.push("", `## ${g}`), (group = g);
    out.push(`- **${n.phase}**, ${stamp(new Date(n.at))}: ${n.text.trim().replace(/\n+/g, "\n  ")}`);
  }
  return out.join("\n") + "\n";
}

/**
 * where(): { code, title, phase } for a sub-test, or { phase } with the name of another view.
 * codes(): the sub-test codes in test order. download(blob, filename) saves a file and returns its path.
 */
export function install({ where, codes, download, say }) {
  const context = h("p", { className: "dim", id: "suggest-where" }), count = h("p", { className: "hint", id: "suggest-count" });
  const text = h("textarea", { id: "suggest-text", rows: 6, placeholder: "What should the next version do differently here?" });
  let here = null;
  const save = async () => {
    const t = text.value.trim();
    if (!t) return say("The note is empty.", true);
    await keep([...(await load()), { at: new Date().toISOString(), code: here.code ?? null, title: here.title ?? null, phase: here.phase, text: t }]);
    text.value = ""; box.close();
    say(`Note saved (${(await load()).length} in all).`);
  };
  const clear = async () => {
    if (!confirm("Delete all suggestion notes? Download them first if you need them.")) return;
    await keep([]); box.close(); say("All suggestion notes are deleted.");
  };
  const run = (fn) => () => fn().catch((e) => say(`Error: ${e.message}`, true));
  const box = h("dialog", { id: "suggest" }, h("h2", {}, "Suggestion for the next version"), context, text, count,
    h("div", { className: "buttons" }, h("button", { type: "button", className: "main", onclick: run(save) }, "Save note"), h("button", { type: "button", onclick: () => box.close() }, "Cancel"),
      h("button", { type: "button", className: "quiet", onclick: run(clear) }, "Delete all notes")));
  text.addEventListener("keydown", (e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); run(save)(); } });
  document.body.append(box);

  const open = async () => {
    here = where();
    context.textContent = here.code ? `${here.code} ${here.title} · ${here.phase}` : here.phase;
    const n = (await load()).length;
    count.textContent = `${n} ${n === 1 ? "note" : "notes"} saved. Alt+Shift+D downloads them.`;
    if (!box.open) box.showModal();
    text.focus();
  };
  const output = async () => {
    const notes = await load();
    if (!notes.length) return say("There are no suggestion notes yet. Alt+Shift+N adds one.");
    const d = new Date(), name = `extension-notes-${stamp(d).replace(/[-: ]/g, "")}${String(d.getSeconds()).padStart(2, "0")}.md`;
    const path = await download(new Blob([markdown(notes, codes())], { type: "text/markdown" }), name);
    say(`Saved ${notes.length} ${notes.length === 1 ? "note" : "notes"} to ${path}`);
  };
  document.addEventListener("keydown", (e) => {
    if (!e.altKey || !e.shiftKey || e.ctrlKey || e.metaKey) return;
    const fn = { KeyN: open, KeyD: output }[e.code];
    if (!fn) return;
    e.preventDefault();
    run(fn)();
  }, true);
}
