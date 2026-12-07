// Put a test file into the page of the assistant. The evaluator checks that it arrived, and always presses Send.

/** Runs in the page, in each frame we may access. Must not use anything from outside the function. */
function pageAttach(file) {
  const all = (root, selector) => [...root.querySelectorAll(selector), ...[...root.querySelectorAll("*")].flatMap((e) => (e.shadowRoot ? all(e.shadowRoot, selector) : []))];
  const accepts = (input) => {
    const rules = (input.accept || "").split(",").map((s) => s.trim().toLowerCase()).filter(Boolean), type = file.type.toLowerCase();
    return !rules.length || rules.some((r) => r === "*/*" || r === "*" || (r.startsWith(".") ? file.name.toLowerCase().endsWith(r) : r.endsWith("/*") ? type.startsWith(r.slice(0, -1)) : r === type));
  };
  const visible = (e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const input = all(document, "input[type=file]").find((e) => !e.disabled && !e.webkitdirectory && accepts(e));
  const box = all(document, "textarea, [contenteditable=true], [contenteditable=plaintext-only], [role=textbox]").filter(visible).pop();
  const method = input ? "input" : box ? "drop" : null;
  if (!file.data || !method) return { method, hasBox: !!box };

  const bytes = Uint8Array.from(atob(file.data), (c) => c.charCodeAt(0));
  const transfer = new DataTransfer();
  transfer.items.add(new File([bytes], file.name, { type: file.type }));
  if (input) {
    input.files = transfer.files;
    for (const type of ["input", "change"]) input.dispatchEvent(new Event(type, { bubbles: true, composed: true }));
  } else {
    for (const type of ["dragenter", "dragover", "drop"]) box.dispatchEvent(new DragEvent(type, { bubbles: true, composed: true, cancelable: true, dataTransfer: transfer }));
  }
  return { method, hasBox: !!box };
}

const TYPES = { md: "text/markdown", txt: "text/plain", csv: "text/csv", json: "application/json", pdf: "application/pdf", png: "image/png", html: "text/html", py: "text/x-python", yaml: "application/yaml",
  docx: "application/vnd.openxmlformats-officedocument.wordprocessingml.document", xlsx: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" };

const base64 = (blob) => new Promise((resolve, reject) => {
  const r = new FileReader();
  r.onload = () => resolve(r.result.slice(r.result.indexOf(",") + 1)); r.onerror = () => reject(r.error);
  r.readAsDataURL(blob);
});

/** Return "input" or "drop", or null if the page offers neither. */
export async function attach(tabId, name, blob) {
  const file = { name, type: TYPES[name.split(".").pop().toLowerCase()] || "application/octet-stream" };
  const run = (target, arg) => chrome.scripting.executeScript({ target: { tabId, ...target }, func: pageAttach, args: [arg] });
  // Look in every frame first, then attach in one, so that the file does not arrive twice.
  const frames = (await run({ allFrames: true }, file)).filter((f) => f.result?.method);
  const rank = (f) => (f.result.method === "input" ? 2 : 0) + (f.result.hasBox ? 1 : 0);
  const best = frames.sort((a, b) => rank(b) - rank(a))[0];
  if (!best) return null;
  const [done] = await run({ frameIds: [best.frameId] }, { ...file, data: await base64(blob) });
  return done.result?.method ?? null;
}
