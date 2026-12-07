/** Create an element. Text goes in as text nodes, never as HTML. */
export function h(tag, props = {}, ...children) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (v === null || v === undefined || v === false) continue;
    if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k in el && k !== "list") el[k] = v;
    else el.setAttribute(k, v);
  }
  el.append(...children.flat(Infinity).filter((c) => c !== null && c !== undefined && c !== false));
  return el;
}

export const isWeb = (url) => /^https?:\/\//i.test(url || "");
export const link = (url, text = url) => (isWeb(url) ? h("a", { href: url, target: "_blank", rel: "noreferrer" }, text) : text);
