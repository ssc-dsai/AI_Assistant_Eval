// DuckDB on OPFS. Every write is checkpointed, so a closed panel loses nothing that was saved.
import * as duckdb from "./vendor/duckdb.js";

const PATH = "opfs://eval.duckdb";
const SCHEMA_VERSION = "4";
let db, conn, queue = Promise.resolve();

export class LockedError extends Error {}

/** Hold a browser lock until this page closes: OPFS allows one open connection. */
function takeLock() {
  return new Promise((resolve, reject) => {
    navigator.locks.request("eval-db", { ifAvailable: true }, (lock) => {
      if (!lock) return void reject(new LockedError("The panel is already open in another window."));
      resolve();
      return new Promise(() => {});
    }).catch(reject);
  });
}

/** Run jobs one at a time. A failed job does not stop the ones after it. */
function serial(job) {
  const result = queue.then(job);
  queue = result.catch(() => {});
  return result;
}

/**
 * Run a prepared statement. DuckDB-Wasm copies parameters to a small stack and crashes on large ones,
 * so bytes and long texts go in as registered files. Our SQL has no "?" other than parameters.
 */
async function run(sql, params) {
  if (!params.length) return conn.query(sql);
  const names = [], small = [];
  let i = 0;
  try {
    for (const p of params) {
      const bytes = p instanceof Uint8Array ? p : typeof p === "string" && p.length > 4000 ? new TextEncoder().encode(p) : null;
      if (!bytes) { small.push(p); names.push(null); continue; }
      const name = `param-${newId()}`;
      await db.registerFileBuffer(name, bytes.slice());      // the buffer is transferred to the worker
      names.push({ name, reader: p === bytes ? "read_blob" : "read_text" });
    }
    const text = sql.replace(/\?/g, () => { const n = names[i++]; return n ? `(SELECT content FROM ${n.reader}('${n.name}'))` : "?"; });
    if (!small.length) return await conn.query(text);
    const statement = await conn.prepare(text);
    try { return await statement.query(...small); } finally { await statement.close(); }
  } finally {
    for (const n of names) if (n) await db.dropFile(n.name);
  }
}

export async function open() {
  await takeLock();
  const worker = new Worker(new URL("./vendor/duckdb-browser-eh.worker.js", import.meta.url));
  db = new duckdb.AsyncDuckDB(new duckdb.VoidLogger(), worker);
  await db.instantiate(new URL("./vendor/duckdb-eh.wasm", import.meta.url).href);
  await db.open({ path: PATH, accessMode: duckdb.DuckDBAccessMode.READ_WRITE, query: { castBigIntToDouble: true } });
  conn = await db.connect();
  await conn.query("SET autoinstall_known_extensions = false");
  await conn.query("SET autoload_known_extensions = false");
  const schema = await (await fetch(new URL("./schema.sql", import.meta.url))).text();
  for (const s of schema.replace(/--.*$/gm, "").split(";")) if (s.trim()) await conn.query(s);
  await write("INSERT INTO meta VALUES ('schema_version', ?) ON CONFLICT DO NOTHING", SCHEMA_VERSION);
  await write("UPDATE meta SET value = '4' WHERE key = 'schema_version' AND value IN ('1', '2', '3')");      // versions 2 to 4 only add a table each, and all exist now
  await setMeta("last_opened", now());
  await checkOnDisk();
  const [{ value }] = await all("SELECT value FROM meta WHERE key = 'schema_version'");
  if (value !== SCHEMA_VERSION) throw new Error(`The database has schema version ${value}; this panel needs ${SCHEMA_VERSION}.`);
}

/** Some DuckDB-Wasm versions (1.33.1-dev57.0) miss the OPFS file and keep everything in memory without an error. */
async function checkOnDisk() {
  const root = await navigator.storage.getDirectory();
  const file = await (await root.getFileHandle(PATH.slice("opfs://".length))).getFile();
  if (!file.size) throw new Error("DuckDB is not saving to disk. Do not use this build: results would be lost.");
}

/** Return rows as plain objects. */
export const all = (sql, ...params) => serial(async () => (await run(sql, params)).toArray().map((r) => r.toJSON()));

/** Change data, then move it from the write-ahead log into the database file. */
export const write = (sql, ...params) => serial(async () => { await run(sql, params); await conn.query("CHECKPOINT"); });

/** Change results. Unlike write, this also makes the panel ask for a new export. */
export async function change(sql, ...params) {
  await write(sql, ...params);
  await setMeta("last_change", newId());
}

export const setMeta = (key, value) => write("INSERT INTO meta VALUES (?, ?) ON CONFLICT DO UPDATE SET value = excluded.value", key, value);
export const getMeta = async (key) => (await all("SELECT value FROM meta WHERE key = ?", key))[0]?.value ?? null;

/** The database file as bytes, and the change it includes. */
export async function snapshot() {
  const lastChange = await getMeta("last_change");
  const bytes = await serial(async () => { await conn.query("CHECKPOINT"); return db.copyFileToBuffer(PATH); });
  return { bytes, lastChange };
}

export const now = () => new Date().toISOString().replace("Z", "");
export const newId = () => crypto.randomUUID();
