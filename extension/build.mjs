// Bundle DuckDB-Wasm into vendor/. The extension never loads code from the network.
import { build } from "esbuild";
import { cpSync, mkdirSync, rmSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const vendor = join(here, "vendor");
const dist = join(here, "node_modules/@duckdb/duckdb-wasm/dist");
rmSync(vendor, { recursive: true, force: true });
mkdirSync(vendor);
await build({
  entryPoints: [join(dist, "duckdb-browser.mjs")],
  bundle: true, format: "esm", minify: true, target: "chrome121",
  outfile: join(vendor, "duckdb.js"),
});
for (const f of ["duckdb-eh.wasm", "duckdb-browser-eh.worker.js"]) cpSync(join(dist, f), join(vendor, f));
console.log("vendor/ built");
