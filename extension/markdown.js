// Show the Markdown of our READMEs and answer keys, and turn pasted HTML into Markdown.
import { h, isWeb, link } from "./dom.js";

const FENCE = /^(\s*)```\s*([\w+#.-]*).*$/;
const ITEM = /^(\s*)([-*+•]|\d+[.)])\s+/;
const RULE = /^\s*([-*_])(\s*\1){2,}\s*$/;
const QUOTE = /^\s*>\s?/;
const HEADING = /^(#{1,6})\s+(.*)$/;
const TABLE = /^\s*\|/;

function inline(text) {
  const out = [], token = /`([^`]+)`|\*\*(.+?)\*\*|\*([^*\s][^*]*)\*|!?\[([^\]]+)\]\(([^)\s]+)[^)]*\)|\\([\\`*_{}[\]()#+.!|>~-])|(?<!\w)__(.+?)__(?!\w)|(?<!\w)_([^_\s][^_]*)_(?!\w)/g;
  let at = 0;
  for (const m of text.matchAll(token)) {
    out.push(text.slice(at, m.index));
    if (m[1]) out.push(h("code", {}, m[1]));
    else if (m[2]) out.push(h("strong", {}, inline(m[2])));
    else if (m[3]) out.push(h("em", {}, inline(m[3])));
    else if (m[6]) out.push(m[6]);
    else if (m[7]) out.push(h("strong", {}, inline(m[7])));
    else if (m[8]) out.push(h("em", {}, inline(m[8])));
    else if (m[0][0] === "!") out.push(`[image: ${m[4]}]`);        // never load images of a reply
    else out.push(isWeb(m[5]) ? link(m[5], m[4]) : m[4]);          // links to other files of the repository do not work here
    at = m.index + m[0].length;
  }
  return [...out, text.slice(at)];
}

/**
 * Return elements. onPrompt(text) supplies the element for a ```text block, which is a prompt to copy.
 * breaks keeps single line breaks, as chat windows do.
 */
export function render(markdown, onPrompt, breaks = false) {
  const lines = markdown.split("\n"), out = [];
  const indent = (s) => s.match(/^\s*/)[0].length;
  for (let i = 0; i < lines.length;) {
    let m;
    if (!lines[i].trim()) { i++; continue; }
    if ((m = lines[i].match(FENCE))) {
      const body = [], kind = m[2], margin = m[1].length;
      for (i++; i < lines.length && lines[i].trim() !== "```"; i++) body.push(lines[i].slice(Math.min(margin, indent(lines[i]))));
      i++;
      out.push(kind === "text" && onPrompt ? onPrompt(body.join("\n")) : h("pre", {}, body.join("\n")));
    } else if ((m = lines[i].match(HEADING))) {
      out.push(h(`h${Math.min(6, m[1].length + 2)}`, {}, inline(m[2].replace(/\s+#+\s*$/, "")))); i++;
    } else if (RULE.test(lines[i])) {
      out.push(h("hr")); i++;
    } else if (QUOTE.test(lines[i])) {
      const body = [];
      for (; i < lines.length && QUOTE.test(lines[i]); i++) body.push(lines[i].replace(QUOTE, ""));
      out.push(h("blockquote", {}, render(body.join("\n"), onPrompt, breaks)));
    } else if (TABLE.test(lines[i])) {
      const rows = [];
      for (; i < lines.length && TABLE.test(lines[i]); i++) rows.push(lines[i].trim().replace(/^\||\|$/g, "").split(/(?<!\\)\|/).map((c) => c.trim()));
      const [head, ...more] = rows, body = more.filter((r, n) => n || !r.every((c) => /^:?-+:?$/.test(c)));
      out.push(h("div", { className: "scroll" }, h("table", {}, h("thead", {}, h("tr", {}, head.map((c) => h("th", {}, inline(c))))),
        h("tbody", {}, body.map((r) => h("tr", {}, r.map((c) => h("td", {}, inline(c)))))))));
    } else if ((m = lines[i].match(ITEM))) {
      const margin = m[1].length, ordered = /\d/.test(m[2]), list = h(ordered ? "ol" : "ul");
      if (ordered) list.start = parseInt(m[2], 10);
      while (i < lines.length && (m = lines[i].match(ITEM)) && m[1].length === margin && /\d/.test(m[2]) === ordered) {
        const width = m[0].length, body = [lines[i].slice(width)];
        for (i++; i < lines.length; i++) {
          const next = lines[i].trim() ? lines[i] : lines.slice(i).find((l) => l.trim());
          if (next === undefined || indent(next) <= margin) break;
          body.push(lines[i].slice(Math.min(width, indent(lines[i]))));
        }
        while (i < lines.length && !lines[i].trim() && ITEM.test(lines[i + 1] || "")) i++;
        list.append(h("li", {}, render(body.join("\n"), onPrompt, breaks)));
      }
      out.push(list);
    } else {
      const body = [];
      for (; i < lines.length && lines[i].trim() && !(body.length && [FENCE, HEADING, TABLE, ITEM, RULE, QUOTE].some((r) => r.test(lines[i]))); i++) body.push(lines[i].trim());
      out.push(h("p", {}, breaks ? body.flatMap((l, n) => [n > 0 && h("br"), inline(l)]) : inline(body.join(" "))));
    }
  }
  return out;
}

const BLOCK = /^(P|DIV|SECTION|ARTICLE|MAIN|HEADER|FOOTER|BLOCKQUOTE|FIGURE|BODY)$/;

function convert(node) {
  if (node.nodeType === Node.TEXT_NODE) return node.data.replace(/\s+/g, " ");
  if (node.nodeType !== Node.ELEMENT_NODE) return "";
  const tag = node.tagName, inner = () => [...node.childNodes].map(convert).join(""), flat = () => inner().replace(/\s+/g, " ").trim();
  if (/^(SCRIPT|STYLE|META|TITLE|BUTTON|SVG|TEMPLATE)$/i.test(tag)) return "";
  if (/^H[1-6]$/.test(tag)) return `\n\n${"#".repeat(+tag[1])} ${flat()}\n\n`;
  if (tag === "BR") return "\n";
  if (tag === "HR") return "\n\n---\n\n";
  if (tag === "PRE") return `\n\n\`\`\`\n${node.textContent.replace(/\n$/, "")}\n\`\`\`\n\n`;
  if (tag === "CODE") return `\`${node.textContent}\``;
  if (tag === "STRONG" || tag === "B") return node.style.fontWeight === "normal" || !flat() ? inner() : `**${flat()}**`;       // Google wraps everything in <b style="font-weight:normal">
  if (tag === "EM" || tag === "I") return flat() ? `*${flat()}*` : "";
  if (tag === "A") return isWeb(node.getAttribute("href")) && flat() ? `[${flat()}](${node.getAttribute("href")})` : inner();
  if (tag === "UL" || tag === "OL") {
    let n = node.start || 1;
    const items = [...node.children].filter((c) => c.tagName === "LI").map((li) => {
      const mark = tag === "OL" ? `${n++}. ` : "- ";
      return mark + [...li.childNodes].map(convert).join("").trim().replace(/\n{2,}/g, "\n").replace(/\n/g, "\n" + " ".repeat(mark.length));
    });
    return `\n\n${items.join("\n")}\n\n`;
  }
  if (tag === "TABLE") {
    const rows = [...node.rows].map((r) => `| ${[...r.cells].map((c) => convert(c).replace(/\s+/g, " ").trim().replace(/\|/g, "\\|")).join(" | ")} |`);
    if (rows.length) rows.splice(1, 0, `|${"---|".repeat(node.rows[0].cells.length)}`);
    return `\n\n${rows.join("\n")}\n\n`;
  }
  return BLOCK.test(tag) ? `\n\n${inner().trim()}\n\n` : inner();
}

/**
 * Choose what to keep from the clipboard. A Copy button usually supplies Markdown as plain text: keep it untouched.
 * Text selected by hand loses its # and - marks, so rebuild them from the HTML.
 */
export function fromClipboard(plain, html) {
  if (!html) return { text: plain, converted: false };
  const doc = new DOMParser().parseFromString(html, "text/html");             // inert: runs no scripts and loads nothing
  const lostHeadings = doc.querySelector("h1,h2,h3,h4,h5,h6") && !/^\s*#{1,6}\s/m.test(plain);
  const lostLists = doc.querySelector("li") && !/^\s*([-*•–+]|\d+[.)])\s/m.test(plain);
  if (plain && !lostHeadings && !lostLists) return { text: plain, converted: false };
  return { text: convert(doc.body).replace(/[ \t]+\n/g, "\n").replace(/\n{3,}/g, "\n\n").trim(), converted: true };
}
