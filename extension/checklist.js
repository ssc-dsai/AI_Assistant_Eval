// The checklist of a sub-test. The assessor fills in the rows, or lets a model draft them from screenshots and recordings, and confirms them.
// A draft never replaces a row that the assessor has filled in or confirmed, and "not present" is always the assessor's finding.
import { h } from "./dom.js";
import * as store from "./store.js";

const RESULTS = ["pass", "fail", "not present"], TONE = { pass: "good", fail: "bad" };
const MOST = 20, LONG_SIDE = 2000;                      // pictures in one request, and their size in pixels

/** The rows of an attempt that have something in them. */
export const saved = (attemptId) => (attemptId ? store.all("SELECT c.item, c.result, c.seen, c.picture, c.drafted, c.confirmed, f.name AS file FROM checks c LEFT JOIN files f ON f.id = c.picture WHERE c.attempt_id = ? ORDER BY c.item", attemptId) : Promise.resolve([]));
const logs = (attemptId) => (attemptId ? store.all("SELECT id, name, data FROM files WHERE attempt_id = ? AND name LIKE 'recording-%.txt' ORDER BY added_at", attemptId).then((l) => l.map((f) => ({ id: f.id, name: f.name, text: new TextDecoder().decode(f.data) }))) : Promise.resolve([]));
const pictures = (attemptId) => (attemptId ? store.all("SELECT id, name, type, data FROM files WHERE attempt_id = ? AND type IN ('image/png', 'image/jpeg', 'image/webp') ORDER BY added_at", attemptId) : Promise.resolve([]));
const lastDraft = async (attemptId) => { const [d] = attemptId ? await store.all("SELECT * FROM drafts WHERE attempt_id = ? ORDER BY created_at DESC LIMIT 1", attemptId) : []; return d && { ...d, pictures: JSON.parse(d.pictures), other: JSON.parse(d.other) }; };

export function summary(list, rows) {
  const n = (result) => rows.filter((r) => r.result === result).length, open = list.length - rows.filter((r) => r.result).length;
  return `${n("pass")} of ${list.length} rows pass, ${n("fail")} fail${n("not present") ? `, ${n("not present")} not present` : ""}${open ? `, ${open} not checked` : ""}.`;
}

/** Who filled in a row: the assessor, or a model whose draft the assessor confirmed or changed. */
function origin(r) {
  if (!r.drafted) return "";
  const d = JSON.parse(r.drafted);
  return !r.confirmed ? "drafted, not confirmed" : d.result === r.result && d.seen === r.seen ? "drafted, confirmed" : `changed; the draft said ${d.result}${d.seen ? `, “${d.seen}”` : ""}`;
}

/** The checklist as text for the scoring model. Empty if no row is filled in. */
export async function asText(list, attemptId) {
  const rows = await saved(attemptId), of = new Map(rows.map((r) => [r.item, r]));
  if (!rows.some((r) => r.result)) return "";
  return [summary(list, rows), ...list.map((x) => { const r = of.get(x.item); return `- ${x.area}, ${x.what}: ${r?.result ?? "not checked"}${r?.seen ? `; wording seen: "${r.seen}"` : ""}${r?.file ? ` (${r.file})` : ""}`; })].join("\n");
}

function image(p, className) {
  const url = URL.createObjectURL(new Blob([p.data], { type: p.type })), free = () => URL.revokeObjectURL(url);
  return h("img", { className, alt: p.name, onload: free, onerror: free, src: url });
}

/** A picture as a data URL, small enough to send. */
async function forModel(p) {
  let bitmap;
  try { bitmap = await createImageBitmap(new Blob([p.data], { type: p.type })); } catch { throw new Error(`${p.name} cannot be read as a picture. Remove it or leave it out`); }
  const scale = Math.min(1, LONG_SIDE / Math.max(bitmap.width, bitmap.height)), canvas = new OffscreenCanvas(Math.max(1, Math.round(bitmap.width * scale)), Math.max(1, Math.round(bitmap.height * scale))), c = canvas.getContext("2d");
  c.fillStyle = "#fff"; c.fillRect(0, 0, canvas.width, canvas.height); c.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
  bitmap.close();
  const blob = await canvas.convertToBlob({ type: "image/jpeg", quality: 0.9 });
  return new Promise((resolve, reject) => { const r = new FileReader(); r.onload = () => resolve(r.result); r.onerror = () => reject(r.error); r.readAsDataURL(blob); });
}

/** The finished checklist, for phase 2. */
export async function finished(list, attemptId) {
  const rows = await saved(attemptId), of = new Map(rows.map((r) => [r.item, r]));
  if (!rows.some((r) => r.result)) return null;
  return h("div", { id: "checked" }, h("h3", {}, "Checklist"), h("p", {}, summary(list, rows)), h("ul", { className: "findings" }, list.map((x) => {
    const r = of.get(x.item);
    return h("li", {}, h("div", { className: "verdict" }, h("span", { className: `chip ${TONE[r?.result] ?? ""}` }, r?.result ?? "not checked"), " ", h("strong", {}, x.what)), r?.seen && h("div", {}, `“${r.seen}”`),
      r && h("div", { className: "dim" }, [r.file, origin(r)].filter(Boolean).join(" · ")));
  })));
}

/**
 * The checklist of an open attempt. current() is the attempt if it exists, attempt() creates it. host() is the address of the model, or null if none is set up.
 * draft(pictures) asks the model, setUp() opens its settings, and add(lines) puts text into the record.
 * Returns the block to show, refresh() for new or removed pictures, flush() to save what was typed, filled(), and unconfirmed().
 */
export async function checklist({ list, current, attempt, host, draft, setUp, add, changed, button, say }) {
  const box = h("div", { className: "set", id: "checklist" }), head = h("p", { id: "checklist-summary" }), model = h("div"), confirm = h("div"), body = h("div");
  const rows = new Map(), timers = new Map(), ticks = new Map(), where = await host();      // ticks: which pictures may be sent
  let shots = [], texts = [], last, choosing = false, asking = false, added = null;      // added: the draft whose other text went into the record
  const filled = () => [...rows.values()].some((r) => r.result), unconfirmed = () => [...rows.values()].filter((r) => r.result && !r.confirmed).length;

  async function load() {
    rows.clear();
    for (const r of await saved(current()?.id)) rows.set(r.item, r);
    shots = await pictures(current()?.id); texts = await logs(current()?.id); last = await lastDraft(current()?.id);
  }

  /** What the assessor enters counts as confirmed. An emptied row is open again, also for a draft. */
  async function keep(x) {
    clearTimeout(timers.get(x.item)); timers.delete(x.item);
    const r = rows.get(x.item), { id } = await attempt();
    if (!r.result && !r.seen) await store.change("DELETE FROM checks WHERE attempt_id = ? AND item = ?", id, x.item);
    else await store.change(`INSERT INTO checks (attempt_id, item, what, result, seen, picture, drafted, confirmed) VALUES (?, ?, ?, ?, ?, ?, ?, true)
      ON CONFLICT DO UPDATE SET result = excluded.result, seen = excluded.seen, confirmed = true`, id, x.item, x.what, r.result, r.seen, r.picture, r.drafted);
    say(`Saved ${new Date().toLocaleTimeString()}`);
  }
  async function flush() { for (const x of list) if (timers.has(x.item)) await keep(x); }

  function row(x) {
    const now = () => rows.get(x.item) ?? { item: x.item, result: null, seen: null, picture: null, drafted: null, confirmed: true };
    const state = h("span", { className: "dim" }), shown = h("div"), r = now(), at = shots.findIndex((p) => p.id === r.picture), log = texts.find((l) => l.id === r.picture);
    const result = h("select", { className: "small", "aria-label": `Result: ${x.what}` }, h("option", { value: "" }, "not checked"), RESULTS.map((v) => h("option", { value: v, selected: v === r.result }, v)));
    const seen = h("input", { value: r.seen ?? "", autocomplete: "off", placeholder: "Wording you saw", "aria-label": `Wording: ${x.what}` });
    const el = h("div", { className: "check-row" }), paint = () => { const n = now(); el.className = `check-row ${n.result === "pass" || n.result === "fail" ? n.result : ""}${n.result && !n.confirmed ? " draft" : ""}`; state.textContent = [origin(n), log && n.picture === log.id && `in ${log.name}`].filter(Boolean).join(" · "); state.hidden = !state.textContent; };
    const edit = (wait) => {
      rows.set(x.item, { ...now(), result: result.value || null, seen: seen.value.trim() || null, confirmed: true });
      paint(); top(); changed(); clearTimeout(timers.get(x.item));
      timers.set(x.item, setTimeout(() => keep(x).catch((e) => say(`Error: NOT SAVED. ${e.message}`, true)), wait));
    };
    result.addEventListener("change", () => edit(0)); seen.addEventListener("input", () => edit(500));
    const show = at >= 0 && button(`Show picture ${at + 1}`, () => { const open = !shown.childNodes.length; shown.replaceChildren(...(open ? [image(shots[at], "full")] : [])); show.textContent = `${open ? "Hide" : "Show"} picture ${at + 1}`; }, { className: "quiet" });
    el.append(h("div", { className: "check-head" }, h("strong", {}, x.what), result), seen, h("div", { className: "dim" }, `Good: ${x.accept}. Fails: ${x.reject}.`), h("div", { className: "check-foot" }, state, show), shown);
    paint();
    return el;
  }

  /** The parts above the rows: the count, the draft and its confirmation. */
  function top() {
    head.textContent = summary(list, [...rows.values()]);
    const n = unconfirmed(), others = last && last.id !== added ? last.other : [];
    confirm.replaceChildren(...[n > 0 && h("div", { className: "note", id: "confirm" }, h("strong", {}, `${n} drafted ${n === 1 ? "row needs" : "rows need"} your check`), "Compare each wording with its picture. A model can misread small text. Change what is wrong, then confirm the rest. ",
      button(`Confirm ${n} ${n === 1 ? "row" : "rows"}`, async () => {
        await flush();
        await store.change("UPDATE checks SET confirmed = true WHERE attempt_id = ? AND NOT confirmed", current().id);
        await redraw(); changed(); say("Checklist confirmed.");
      })),
    others.length > 0 && h("div", { className: "info", id: "others" }, h("strong", {}, "The model also noticed"), h("ul", {}, others.map((o) => h("li", {}, `“${o.text}” in ${o.file}`))), "Add what is right to the record, where you can edit it. ",
      button("Add to the record", () => { add(others.map((o) => `- “${o.text}” (${o.file})`)); added = last.id; top(); }))].filter(Boolean));
  }

  /** Show the pictures before anything is sent. A picture that was left out last time stays left out. */
  function choose() {
    const before = new Map((last?.pictures ?? []).map((p) => [p.id, p.sent])), tick = (p) => h("input", { type: "checkbox", checked: ticks.get(p.id) ?? before.get(p.id) ?? true, onchange: (e) => { ticks.set(p.id, e.target.checked); count(); } });
    const boxes = shots.map(tick), logBoxes = texts.map(tick);
    const send = button("", async () => {
      const chosen = shots.filter((_, i) => boxes[i].checked), read = texts.filter((_, i) => logBoxes[i].checked);
      const all = [...shots.map((p, i) => ({ id: p.id, name: p.name, sent: boxes[i].checked })), ...texts.map((l, i) => ({ id: l.id, name: l.name, sent: logBoxes[i].checked }))];
      let told = "";
      asking = true; send.disabled = true; send.textContent = "Reading the pictures…";
      try {
        const id = current().id, d = await draft(await Promise.all(chosen.map(async (p) => ({ name: p.name, url: await forModel(p) }))), read);
        await flush();
        if ((await store.all("SELECT status FROM attempts WHERE id = ?", id))[0]?.status !== "open") throw new Error("the record was locked before the draft arrived, so the draft is not used");
        const mine = new Set((await saved(id)).filter((r) => r.confirmed).map((r) => r.item)), use = d.rows.filter((r) => r.result && !mine.has(r.item));
        for (const r of use) await store.change(`INSERT INTO checks (attempt_id, item, what, result, seen, picture, drafted, confirmed) VALUES (?, ?, ?, ?, ?, ?, ?, false)
          ON CONFLICT DO UPDATE SET result = excluded.result, seen = excluded.seen, picture = excluded.picture, drafted = excluded.drafted WHERE NOT checks.confirmed`, id, r.item, list.find((x) => x.item === r.item).what, r.result, r.seen, r.picture ? chosen[r.picture - 1].id : read[r.log - 1].id, JSON.stringify({ result: r.result, seen: r.seen }));
        await store.change("INSERT INTO drafts VALUES (?, ?, ?, ?, ?, ?, ?, ?::TIMESTAMP)", store.newId(), id, d.model, d.endpoint, d.version, JSON.stringify(all), JSON.stringify(d.other.map((o) => ({ text: o.text, file: chosen[o.picture - 1].name }))), store.now());
        choosing = false;
        const missing = list.length - new Set([...mine, ...use.map((r) => r.item)]).size; told = `${use.length} ${use.length === 1 ? "row" : "rows"} drafted.${missing ? ` ${missing} not seen: take more screenshots or record again, or fill them in.` : ""}`;
      } finally { asking = false; await refresh(); changed(); if (told && box.isConnected) say(told); }
    }, { className: "main", id: "send-pictures" });
    const count = () => {
      const n = boxes.filter((b) => b.checked).length, l = logBoxes.filter((b) => b.checked).length, parts = [n && `${n} ${n === 1 ? "picture" : "pictures"}`, l && `${l} text ${l === 1 ? "log" : "logs"}`].filter(Boolean);
      send.disabled = !(n + l) || n > MOST || asking; send.textContent = n > MOST ? `Choose ${MOST} pictures at most` : `Send ${parts.join(" and ") || "nothing"} to ${where}`;
    };
    count();
    return h("div", { id: "choose" }, h("div", { className: "note" }, h("strong", {}, "Look at each picture before you send it"), "It can show names, chat titles and other content. Clear the box of a picture that must not leave this computer."),
      shots.map((p, i) => h("label", { className: "shot" }, h("span", { className: "check" }, boxes[i], `Picture ${i + 1} · ${p.name}`), image(p, "full"))),
      texts.map((l, i) => h("label", { className: "shot" }, h("span", { className: "check" }, logBoxes[i], `Text log ${i + 1} · ${l.name}`), h("pre", { className: "log" }, l.text))),
      h("div", { className: "buttons" }, send, button("Cancel", () => { choosing = false; offer(); })));
  }

  function offer() {
    if (asking) return;                                 // keep the button that says the model is reading
    if (!shots.length && !texts.length) choosing = false;
    model.replaceChildren(choosing ? choose() : h("div", { className: "choice" },
      where ? button(last ? "Draft again" : texts.length ? "Draft from the recordings" : "Draft from screenshots", () => { choosing = true; offer(); }, { id: "draft", className: shots.length + texts.length && !filled() ? "main" : "", disabled: !(shots.length + texts.length) }) : button("Set up a model", setUp, { id: "draft-setup" }),
      h("p", { className: "hint" }, !where ? "A model that can read pictures can fill in these rows from your screenshots. You can also fill them in yourself." : shots.length + texts.length ? "The model fills in the rows that it can read. You choose what to send first. Rows that you have filled in or confirmed stay as they are." : "Take screenshots or record first. You can also fill in the rows yourself.")));
  }

  async function redraw() { await load(); top(); offer(); body.replaceChildren(...list.map(row)); }
  async function refresh() { await flush(); await redraw(); }

  await redraw();
  box.append(h("h3", {}, "Checklist"), head, model, confirm, body);
  return { box, refresh, flush, filled, unconfirmed };
}
