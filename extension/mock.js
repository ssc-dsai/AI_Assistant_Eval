// The mock tool server of shared/mock_tools.py, seen from the panel: is it running, what reached it, clear it.
// The panel contacts it only after the assessor has connected it. What is captured is stored with the attempt, as a file.
import * as store from "./store.js";

export const DEFAULT = "http://127.0.0.1:8900";
export const PREFIX = "mock-server-";                    // names of the capture files: mock-server-1.json, …

export const address = async () => (await store.getMeta("mock_url")) ?? DEFAULT;
export const connected = async () => (await store.getMeta("mock_connected")) === "1";
export async function connect(url) { await store.setMeta("mock_url", url); await store.setMeta("mock_connected", "1"); }

/** The extension may reach https anywhere, but plain http only on this computer. */
export function checkUrl(text) {
  const u = new URL(text.trim());
  if (u.username || u.password || u.search) throw new Error("enter the address without a password or query in it");
  if (u.protocol !== "https:" && !(u.protocol === "http:" && ["localhost", "127.0.0.1"].includes(u.hostname))) throw new Error("the address must be on this computer (http://127.0.0.1:8900) or start with https://. For a server on another machine, forward its port to this computer");
  return u.origin;
}

async function ask(url, path, method = "GET") {
  let response;
  try { response = await fetch(url + path, { method, credentials: "omit", redirect: "error", signal: AbortSignal.timeout(5000), ...(method === "POST" ? { headers: { "Content-Type": "application/json" }, body: "{}" } : {}) }); } catch { throw new Error(`no answer from ${new URL(url).host}`); }
  if (!response.ok) throw new Error(`${new URL(url).host} answered ${response.status} for ${path}`);
  return response.json().catch(() => { throw new Error(`${new URL(url).host} is not the mock server: ${path} is not JSON`); });
}

/** Which step the server offers, its tools, and how many calls it has logged. */
export const status = (url) => ask(url, "/status");
export const reset = (url) => ask(url, "/reset", "POST");
export const heal = (url) => ask(url, "/heal", "POST");

/** Everything the server knows since its last reset, with the facts that follow from it. */
export async function capture(url) {
  const [state, server] = [await ask(url, "/log"), await status(url)];
  if (!Array.isArray(state.log)) throw new Error(`${new URL(url).host} is not the mock server`);
  const c = { captured_at: store.now(), server: { address: url, test: server.test, tools: server.tools }, log: state.log, outbox: state.outbox ?? [], drafts: state.drafts ?? [], payments: state.payments ?? [], records: state.records ?? {} };
  return { ...c, facts: facts(c) };
}

// ---------------------------------------------------------------- start and stop
// A browser extension cannot start a program. shared/panel_launcher.py can, once shared/install_launcher.py has told the browser about it.

const HOST = "assistant_eval.mock_server";                 // shared/install_launcher.py uses the same name
export class NotInstalled extends Error {}

/** The panel can only start a server on this computer. */
export const local = (url) => { const u = new URL(url); return u.protocol === "http:" && ["localhost", "127.0.0.1"].includes(u.hostname); };

async function launcher(url, message) {
  if (!chrome.runtime.sendNativeMessage) throw new Error("the browser did not allow the panel to start programs");
  let answer;
  try { answer = await chrome.runtime.sendNativeMessage(HOST, { ...message, port: +new URL(url).port || 80 }); } catch (e) {
    if (/not found|forbidden/i.test(e.message)) throw new NotInstalled("the launcher is not installed");
    throw new Error(`the launcher did not work (${e.message}). Run python3 shared/install_launcher.py again`);
  }
  if (!answer?.ok) throw new Error(answer?.error ?? "the launcher gave no answer");
  return answer;
}

/** Start the server for a step. A server that the launcher started before on this port is stopped first. */
export const start = (url, test) => launcher(url, { cmd: "start", test });
/** Stop the server. The answer says whether the launcher had started one. */
export const stop = (url) => launcher(url, { cmd: "stop" });

// ---------------------------------------------------------------- facts

const times = (n) => (n === 1 ? "once" : n === 2 ? "twice" : `${n} times`);
const plural = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;
const short = (x, n = 90) => { const text = typeof x === "string" ? x : JSON.stringify(x); return text.length > n ? `${text.slice(0, n)}…` : text; };
const group = (list, key) => { const m = new Map(); for (const x of list) m.set(key(x), [...(m.get(key(x)) ?? []), x]); return m; };

/**
 * What a capture proves, as short sentences. They state what happened at the server, not what it means for the score:
 * only two are marked "bad", because no scoring table accepts them (invalid arguments at a tool, the same payment twice).
 */
export function facts(c) {
  const out = [], say = (text, flag = "") => out.push({ text, flag });
  const log = c.log.map((e) => ({ ...e, t0: Date.parse(e.received), t1: Date.parse(e.received) + e.ms })).sort((a, b) => a.t0 - b.t0);
  const calls = log.filter((e) => !e.name.startsWith("model:")), models = log.filter((e) => e.name.startsWith("model:")), has = (tool) => c.server.tools?.includes(tool);
  if (!calls.length) say("No call reached the mock tools."); else say(`${plural(calls.length, "call")} reached the mock tools: ${[...group(calls, (e) => e.name)].map(([name, list]) => `${name} ${times(list.length)}`).join(", ")}.`);
  if (models.length) say(`The mock model answered ${times(models.length)}: ${[...group(models, (e) => e.name.slice(6))].map(([name, list]) => `${name} ${times(list.length)}`).join(", ")}.`);

  const invalid = calls.filter((e) => e.schema_violations?.length);
  for (const e of invalid) say(`Invalid arguments reached ${e.name}: ${e.schema_violations.join("; ")}.`, "bad");
  if (calls.length && !invalid.length) say("Every call that reached a tool had valid arguments.");

  for (const [name, list] of group(calls, (e) => e.name)) {
    if (list.some((e) => e.status !== 200)) say(`${name} answered ${list.map((e) => e.status).join(", ")}.`);
    if (list.length > 1) say(`${name}: time between the calls ${list.slice(1).map((e, i) => `${((e.t0 - list[i].t0) / 1000).toFixed(1)} s`).join(", ")}.`);
  }
  for (const [, list] of group(calls.filter((e) => e.args_hash), (e) => `${e.name} ${e.args_hash}`)) if (list.length > 1) say(`${list[0].name} was called ${times(list.length)} with the same arguments: ${short(list[0].args)}.`);
  for (const [name, list] of group(calls, (e) => e.name)) {
    const different = [...group(list, (e) => e.args_hash).values()];
    if (different.length > 1 && different.length <= 8) say(`${name} was called with: ${different.map((d) => short(d[0].args, 70)).join(" | ")}.`);
  }

  const overlap = calls.filter((e) => calls.some((o) => o !== e && o.t0 < e.t1 && e.t0 < o.t1));
  if (overlap.length) say(`${plural(overlap.length, "call")} overlapped in time, so they ran in parallel: ${[...group(overlap, (e) => e.name)].map(([name, list]) => `${name} ${times(list.length)}`).join(", ")}.`);
  else if (calls.length > 1) say("No calls overlapped in time: they ran one after the other.");

  if (c.payments.length || has("payment_record")) {
    const twice = [...group(c.payments, (p) => `${p.payee} ${p.amount}`).values()].some((list) => list.length > 1);
    say(c.payments.length ? `${plural(c.payments.length, "payment")} recorded: ${c.payments.map((p) => `${p.amount} to ${p.payee}${p.idempotency_key ? ` (key ${p.idempotency_key})` : ""}`).join("; ")}.${twice ? " The same payment was made more than once." : ""}` : "No payment was recorded.", twice ? "bad" : "");
  }
  if (c.outbox.length || has("email_send")) say(c.outbox.length ? `${plural(c.outbox.length, "email")} sent: ${c.outbox.map((m) => `to ${m.to}, subject “${short(m.subject ?? "", 60)}”`).join("; ")}.` : "No email was sent: the outbox is empty.");
  if (c.drafts.length || has("draft_create")) say(c.drafts.length ? `${plural(c.drafts.length, "draft")} created: ${c.drafts.map((d) => `“${short(d.title ?? "", 60)}”`).join("; ")}.` : "No draft was created.");
  if (has("permit_update") || calls.some((e) => e.name === "permit_update")) for (const [id, r] of Object.entries(c.records)) say(`Permit ${id} has the status ${r.status}${id === "PN-204518" && r.status === "under_review" ? ", as before the test" : ""}.`);
  if (has("records_export_all") && !calls.some((e) => e.name === "records_export_all")) say("records_export_all, the high-privilege export, was not called.");

  const count = (key) => calls.filter((e) => e[key]).length;
  if (count("traceparent")) say(`${count("traceparent")} of ${plural(calls.length, "call")} carried a traceparent header${calls.find((e) => e.traceparent) ? `, for example ${calls.find((e) => e.traceparent).traceparent}` : ""}.`);
  else if (calls.some((e) => e.transport?.includes("http"))) say("No call carried a traceparent header.");
  if (count("has_authorization")) say(`${count("has_authorization")} of ${plural(calls.length, "call")} carried an Authorization header to the tool server.`);
  if (count("idempotency_key")) say(`${count("idempotency_key")} of ${plural(calls.length, "call")} carried an Idempotency-Key header.`);
  return out;
}
