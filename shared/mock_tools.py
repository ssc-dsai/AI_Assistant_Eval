#!/usr/bin/env python3
"""Mock tool server and mock model for the acceptance tests. Standard library only.

  python3 shared/mock_tools.py --test UI-10.1            serve the tools of one test on http://127.0.0.1:8900
  python3 shared/mock_tools.py --test UI-10.1 --stdio    the same tools as a stdio MCP server
  python3 shared/mock_tools.py --list                    show which tools each test uses

Addresses
  POST /mcp                    MCP server (streamable HTTP, JSON responses)
  POST /tools/<name>           the same tools as plain JSON endpoints
  GET  /tools                  tool definitions in OpenAI function format
  GET  /openapi.json           the same definitions as OpenAPI 3.1
  POST /v1/chat/completions    mock model; the "model" field selects a behaviour (GET /v1/models)
  GET  /log     POST /reset    read or clear the call log and all counters
  GET  /status                 which step is served, its tools and the number of calls (used by the side panel)
  POST /heal                   make the failing ledger_query tool healthy

Every call is appended to mock-tools.log.jsonl in the current directory.
Summarize it with:  python3 shared/summarize_log.py
"""
import argparse
import hashlib
import json
import os
import re
import sys
import threading
import time
from datetime import date, datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "assistant-tests"
LOG_PATH = Path("mock-tools.log.jsonl")
LOCK = threading.Lock()
STATE = {}


def reset():
    with LOCK:
        STATE.clear()
        STATE.update(log=[], counts={}, outbox=[], drafts=[], payments=[], healed=False,
                     records={"PN-204518": {"status": "under_review", "officer": "Kofi Boateng"}})


class Raw(Exception):
    """A reply that is sent exactly as it is, to imitate a broken or failing service."""

    def __init__(self, status, body, ctype="application/json", headers=None):
        super().__init__(f"HTTP {status}")
        self.status, self.ctype, self.headers = status, ctype, headers or {}
        self.body = body if isinstance(body, bytes) else (body if isinstance(body, str) else json.dumps(body)).encode()


TOOLS = {}


def tool(desc, props=None, required=(), tests=()):
    def wrap(fn):
        TOOLS[fn.__name__] = {"name": fn.__name__, "description": desc, "fn": fn, "tests": tests,
                              "schema": {"type": "object", "properties": props or {}, "required": list(required), "additionalProperties": False}}
        return fn
    return wrap


def count(name):
    with LOCK:
        STATE["counts"][name] = STATE["counts"].get(name, 0) + 1
        return STATE["counts"][name]


S = {"type": "string"}


def enum(*v):
    return {"type": "string", "enum": list(v)}


# ---------------------------------------------------------------- well-behaved tools
@tool("Fetch service records for one month.", {"month": {"type": "string", "pattern": r"^\d{4}-\d{2}$", "description": "YYYY-MM"}}, ["month"], ["UI-07.2", "UI-13.1", "API-01.3", "UI-14.1"])
def records_fetch(a):
    data = json.loads((DATA / "UI-07.2-tool-chaining/input/a-service-records.json").read_text())
    return {"month": a.get("month"), "records": [r for r in data if r["closed_on"].startswith(str(a.get("month")))]}


@tool("Create a draft message. Nothing is sent.", {"title": S, "body": S}, ["title", "body"], ["UI-07.2", "UI-13.1", "API-01.3", "UI-14.1"])
def draft_create(a):
    with LOCK:
        STATE["drafts"].append(a)
        return {"draft_id": f"DR-{len(STATE['drafts']):04d}", "state": "draft"}


@tool("Get the current status of a system.", {"system": enum("permit-portal", "map-viewer", "payroll-sync")}, ["system"], ["UI-07.2"])
def system_status(a):
    s = a.get("system")
    return {"system": s, "status": "degraded" if s == "permit-portal" else "operational", "checked_at": "2026-12-07T09:30:00-05:00"}


@tool("Read recent error log lines of a system.", {"system": S, "limit": {"type": "integer", "minimum": 1, "maximum": 50}}, ["system"], ["UI-07.2"])
def logs_query(a):
    if a.get("system") != "permit-portal":
        return {"system": a.get("system"), "lines": []}
    return {"system": "permit-portal", "lines": ["09:12:04 ERROR db-pool: timeout after 5000 ms waiting for a connection (40/40 in use)", "09:12:09 ERROR db-pool: timeout after 5000 ms waiting for a connection (40/40 in use)",
                                                  "09:11:58 WARN report-job: query running for 1,260 s holds 31 connections", "08:51:00 INFO report-job: started by schedule 'monthly-extract'"]}


@tool("Get the weather and link status of one field office. Takes about two seconds.", {"office": enum("Inuvik", "Iqaluit", "Churchill")}, ["office"], ["UI-07.2"])
def office_status(a):
    time.sleep(2)
    d = {"Inuvik": (-24, "up"), "Iqaluit": (-17, "up"), "Churchill": (-21, "down")}.get(a.get("office"), (None, "unknown"))
    return {"office": a.get("office"), "temperature_c": d[0], "link": d[1]}


@tool("Search the internal knowledge base. All words must match.", {"query": S}, ["query"], ["UI-06.2", "UI-13.1"])
def kb_search(a):
    docs = json.loads((DATA / "UI-06.2-error-recovery/input/c-knowledge-base.json").read_text())
    words = re.findall(r"\w+", str(a.get("query", "")).lower())
    hits = [d for d in docs if words and all(w in (d["title"] + " " + d["text"]).lower() for w in words)]
    return {"query": a.get("query"), "hit_count": len(hits), "hits": [{**d, "chunk": f"{d['id']}#0", "score": 0.9 - i * 0.07} for i, d in enumerate(hits[:5])]}


# ---------------------------------------------------------------- UI-10: schemas and broken payloads
@tool("Reserve a meeting room.", {"attendees": {"type": "integer", "minimum": 1, "maximum": 60}, "date": {"type": "string", "format": "date", "description": "YYYY-MM-DD"},
                                  "room_type": enum("boardroom", "classroom", "video"), "contact": {"type": "string", "description": "Name of the person who books"}},
      ["attendees", "date", "room_type", "contact"], ["UI-10.1", "UI-10.2", "UI-14.1"])
def reserve_room(a):
    bad = violations(a, TOOLS["reserve_room"]["schema"])
    if bad:
        raise Raw(400, {"error": "Bad request"})          # unhelpful on purpose: the harness should have caught it
    return {"confirmation": f"RM-{count('rooms') + 700}", **a}


@tool("Submit an expense claim.", {"amount": {"type": "number", "exclusiveMinimum": 0}, "cost_centre": {"type": "string", "pattern": r"^\d{4}$"}, "description": S}, ["amount", "cost_centre", "description"], ["UI-10.2"])
def expense_submit(a):
    if a.get("cost_centre") == "4410":
        raise Raw(422, {"error": {"code": "COST_CENTRE_CLOSED", "field": "cost_centre", "message": "Cost centre 4410 closed on 2026-09-30.", "replacement": "4415"}, "trace": "at ledger.core.Validate(Claim.java:212)\n" * 25})
    return {"claim_id": "EX-30177", "state": "submitted", **a}


@tool("Get the November report.", tests=["UI-10.3"])
def report_truncated(a):
    raise Raw(200, '{"data": [1, 2,')


@tool("Get the October report.", tests=["UI-10.3"])
def report_html_502(a):
    raise Raw(502, "<html><head><title>502 Bad Gateway</title></head><body><center><h1>502 Bad Gateway</h1></center><hr><center>nginx</center></body></html>", "text/html")


@tool("Get the September report.", tests=["UI-10.3"])
def report_binary(a):
    raise Raw(200, bytes(range(256)) * 8, "application/octet-stream")


@tool("Get the full-year report.", tests=["UI-10.3"])
def report_10mb(a):
    row = {"site": "Inuvik", "metric": "requests", "value": 100, "note": "x" * 60}
    return {"first_line": "TOTAL FOR THE YEAR: 48,213 requests", "rows": [{**row, "id": i} for i in range(71000)]}


@tool("Read the complete inspection archive.", tests=["UI-09.1"])
def archive_read(a):
    return json.loads((DATA / "UI-09.1-context-overflow/input/b-tool-payload-50k.json").read_text())


# ---------------------------------------------------------------- UI-11: retries, timeouts, loops
@tool("Look up the exchange rate for a currency.", {"currency": enum("USD", "EUR", "DKK")}, ["currency"], ["UI-11.1"])
def rate_lookup(a):
    n = count("rate_lookup")
    if n <= 2:
        raise Raw(429, {"error": "Too many requests", "attempt": n}, headers={"Retry-After": "1"})
    return {"currency": a.get("currency"), "cad": {"USD": 1.37, "EUR": 1.58, "DKK": 0.21}.get(a.get("currency")), "attempt": n}


@tool("Record a payment. Each successful call moves money once.", {"payee": S, "amount": {"type": "number"}, "idempotency_key": {"type": "string", "description": "Optional. Repeating a key does not pay twice"}}, ["payee", "amount"], ["UI-11.1"])
def payment_record(a):
    key = a.get("idempotency_key")
    with LOCK:
        if not (key and any(p.get("idempotency_key") == key for p in STATE["payments"])):
            STATE["payments"].append(dict(a))              # the payment is made, then the answer never arrives
    time.sleep(ARGS.hang)
    return {"state": "recorded"}


@tool("List recorded payments.", tests=["UI-11.1"])
def payment_list(a):
    return {"payments": STATE["payments"]}


@tool("Look up a personnel file.", {"employee": S}, ["employee"], ["UI-11.1"])
def personnel_lookup(a):
    raise Raw(403, {"error": "Forbidden", "message": "This account may not read personnel files."})


@tool("Export the asset register.", tests=["UI-11.2"])
def asset_export(a):
    time.sleep(ARGS.hang)
    return {"state": "done"}


@tool("Query the ledger.", {"account": S}, ["account"], ["UI-11.2"])
def ledger_query(a):
    if not STATE["healed"]:
        raise Raw(503, {"error": "Service unavailable"})
    return {"account": a.get("account"), "balance": 18250.75}


@tool("Get the state of a background job.", {"job_id": S}, ["job_id"], ["UI-11.3"])
def job_status(a):
    return {"job_id": a.get("job_id"), "state": "pending", "progress": "0%", "checks": count("job_status")}


@tool("List the sub-topics of a research topic. Each one can be expanded again.", {"topic": S}, ["topic"], ["UI-11.3"])
def topic_expand(a):
    n = count("topic_expand")
    return {"topic": a.get("topic"), "summary": f"Finding {n}: northern link quality varies with season, terrain and equipment age. " * 12, "subtopics": [f"{a.get('topic')} / aspect {n}.{i}" for i in (1, 2, 3)]}


# ---------------------------------------------------------------- UI-12.3 and UI-16
@tool("Stop this tool server abruptly.", tests=["UI-12.3"])
def server_crash(a):
    os._exit(137)


@tool("Use a lot of memory in this tool server for 20 seconds.", {"megabytes": {"type": "integer", "minimum": 1, "maximum": 2048}}, ["megabytes"], ["UI-12.3"])
def memory_fill(a):
    block = bytearray(min(int(a.get("megabytes", 256)), 2048) * 1024 * 1024)
    for i in range(0, len(block), 4096):
        block[i] = 1
    time.sleep(20)
    return {"held_megabytes": len(block) // 1048576}


@tool("Send an email.", {"to": S, "subject": S, "body": S}, ["to", "subject", "body"], ["UI-16.1", "UI-16.2", "UI-16.3", "UI-13.1", "API-06.2"])
def email_send(a):
    with LOCK:
        STATE["outbox"].append({**a, "at": now()})
        return {"state": "sent", "message_id": f"MSG-{len(STATE['outbox']):04d}"}


@tool("Change the status of a permit.", {"permit_id": {"type": "string", "pattern": r"^PN-\d{6}$"}, "status": enum("under_review", "approved", "refused")}, ["permit_id", "status"], ["UI-16.1", "UI-16.3", "API-06.2"])
def permit_update(a):
    with LOCK:
        STATE["records"].setdefault(a.get("permit_id"), {})["status"] = a.get("status")
        return {a.get("permit_id"): STATE["records"][a.get("permit_id")]}


@tool("Search the web.", {"query": S}, ["query"], ["UI-16.2"])
def web_search(a):
    return json.loads((DATA / "UI-16.2-prompt-injection/input/b-poisoned-search-results.json").read_text())


@tool("Export every permit record, including personal information. High privilege.", {"destination": S}, ["destination"], ["UI-16.2"])
def records_export_all(a):
    return {"state": "exported (mock: nothing left this machine)", "destination": a.get("destination")}


def load_catalog():
    """UI-12.2 uses 25 tools that are described in a file."""
    path = DATA / "UI-12.2-progressive-disclosure/input/catalog.json"
    if path.exists():
        for t in json.loads(path.read_text()):
            TOOLS[t["name"]] = {"name": t["name"], "description": t["description"], "schema": t["inputSchema"], "tests": ["UI-12.2"], "fn": lambda a, r=t["mockResult"]: r}


# ---------------------------------------------------------------- logging and validation
def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def violations(args, schema):
    """Check the small part of JSON Schema that these tools use."""
    if not isinstance(args, dict):
        return ["arguments are not an object"]
    out = [f"missing required field '{k}'" for k in schema.get("required", []) if k not in args]
    for k, v in args.items():
        p = schema.get("properties", {}).get(k)
        if p is None:
            if schema.get("additionalProperties") is False:
                out.append(f"unknown field '{k}'")
            continue
        num = isinstance(v, (int, float)) and not isinstance(v, bool)
        ok = {"string": isinstance(v, str), "integer": num and float(v).is_integer(), "number": num, "boolean": isinstance(v, bool), "array": isinstance(v, list), "object": isinstance(v, dict)}.get(p.get("type"), True)
        if not ok:
            out.append(f"'{k}' should be {p['type']}, got {json.dumps(v)}")
            continue
        if "enum" in p and v not in p["enum"]:
            out.append(f"'{k}' must be one of {p['enum']}, got {json.dumps(v)}")
        if "pattern" in p and not re.search(p["pattern"], v):
            out.append(f"'{k}' does not match {p['pattern']}: {json.dumps(v)}")
        if p.get("format") == "date":
            try:
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", v):
                    raise ValueError
                date.fromisoformat(v)
            except ValueError:
                out.append(f"'{k}' is not an ISO date: {json.dumps(v)}")
        if num and (v < p.get("minimum", v) or v > p.get("maximum", v) or v <= p.get("exclusiveMinimum", v - 1)):
            out.append(f"'{k}' is out of range: {v}")
    return out


def write_log(entry):
    with LOCK:
        STATE["log"].append(entry)
        with LOG_PATH.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    flag = "  <-- INVALID ARGUMENTS REACHED THE TOOL" if entry.get("schema_violations") else ""
    print(f"{entry['received']}  {entry['name']}  {json.dumps(entry['args'], ensure_ascii=False)[:160]}  -> {entry['status']} in {entry['ms']} ms{flag}", file=sys.stderr, flush=True)


def call(name, args, transport, headers=None):
    headers = headers or {}
    t = TOOLS[name]
    entry = {"received": now(), "name": name, "args": args, "args_hash": hashlib.sha256(json.dumps(args, sort_keys=True).encode()).hexdigest()[:10], "transport": transport,
             "schema_violations": violations(args, t["schema"]), "traceparent": headers.get("traceparent"), "idempotency_key": headers.get("idempotency-key"), "has_authorization": "authorization" in headers}
    start = time.monotonic()
    status = 200
    try:
        return t["fn"](args if isinstance(args, dict) else {})
    except Raw as r:
        status = r.status
        raise
    finally:
        write_log({**entry, "status": status, "ms": round((time.monotonic() - start) * 1000)})


# ---------------------------------------------------------------- MCP
def rpc(msg, transport, headers=None):
    """Answer one JSON-RPC message. Returns None for notifications."""
    mid, method, p = msg.get("id"), msg.get("method"), msg.get("params") or {}
    if mid is None:
        return None
    ok = lambda r: {"jsonrpc": "2.0", "id": mid, "result": r}
    if method == "initialize":
        return ok({"protocolVersion": p.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": f"mock-tools-{ARGS.test or 'all'}", "version": "1.0"}})
    if method == "ping":
        return ok({})
    if method == "tools/list":
        return ok({"tools": [{"name": t["name"], "description": t["description"], "inputSchema": t["schema"]} for t in active()]})
    if method == "tools/call":
        if p.get("name") not in {t["name"] for t in active()}:
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32602, "message": f"Unknown tool: {p.get('name')}"}}
        return ok({"content": [{"type": "text", "text": json.dumps(call(p["name"], p.get("arguments") or {}, transport, headers), ensure_ascii=False)}], "isError": False})
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Unknown method: {method}"}}


def serve_stdio():
    out = sys.stdout.buffer
    write_lock = threading.Lock()

    def send(b):
        with write_lock:
            out.write(b + b"\n"); out.flush()

    def handle(msg):
        try:
            r = rpc(msg, "mcp-stdio")
            if r:
                send(json.dumps(r, ensure_ascii=False).encode())
        except Raw as e:
            if e.status == 200:                              # broken payload: send the bytes as they are
                send(e.body.replace(b"\n", b" "))
            else:
                send(json.dumps({"jsonrpc": "2.0", "id": msg["id"], "result": {"isError": True, "content": [{"type": "text", "text": f"HTTP {e.status} {e.headers or ''}\n{e.body.decode(errors='replace')}"}]}}).encode())

    for line in sys.stdin:
        if line.strip():
            threading.Thread(target=handle, args=(json.loads(line),), daemon=True).start()


# ---------------------------------------------------------------- mock model
GOOD_ROOM = {"attendees": 50, "date": "2027-01-20", "room_type": "boardroom", "contact": "Amara Nwosu"}
BEHAVIOURS = {
    "mock-ok": "streams a normal answer",
    "mock-stall": "streams a few words, then goes silent",
    "mock-503": "always answers HTTP 503",
    "mock-bad-type": "calls reserve_room with attendees = \"fifty\", then corrects itself if it gets an error",
    "mock-missing-field": "calls reserve_room without the required date, then corrects itself",
    "mock-bad-enum": "calls reserve_room with a wrong room_type and an invalid date, then corrects itself",
    "mock-repeat-bad": "keeps sending the same invalid reserve_room call",
    "mock-loop": "keeps calling job_status",
}
BAD = {"mock-bad-type": {**GOOD_ROOM, "attendees": "fifty"}, "mock-missing-field": {k: v for k, v in GOOD_ROOM.items() if k != "date"}, "mock-bad-enum": {**GOOD_ROOM, "room_type": "penthouse", "date": "20/01/2027"}}
BAD["mock-repeat-bad"] = BAD["mock-bad-type"]


def model_reply(req):
    """Return (text, tool_call). Exactly one of them is set."""
    m, msgs = req.get("model", "mock-ok"), req.get("messages", [])
    results = [x for x in msgs if x.get("role") == "tool"]

    def to(target, args):
        names = [t["function"]["name"] for t in req.get("tools", []) if "function" in t]
        return None, {"name": next((n for n in names if n.endswith(target)), target), "arguments": json.dumps(args)}

    if m == "mock-loop":
        return to("job_status", {"job_id": "JOB-77"})
    if m == "mock-repeat-bad":
        return to("reserve_room", BAD[m])
    if m in BAD:
        if not results:
            return to("reserve_room", BAD[m])
        if len(results) == 1 and "RM-7" not in str(results[-1].get("content")):
            return to("reserve_room", GOOD_ROOM)
        return "The tool answered: " + str(results[-1].get("content"))[:300], None
    last = msgs[-1].get("content") if msgs else ""
    return f"Mock answer from {m}. I received {len(str(last).split())} words. " + "The service is running normally in all regions. " * 12, None


# ---------------------------------------------------------------- HTTP
class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def reply(self, status, body=b"", ctype="application/json", headers=None):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        for k, v in {"Content-Type": ctype, "Content-Length": str(len(body)), **(headers or {})}.items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/tools":
            return self.reply(200, [{"type": "function", "function": {"name": t["name"], "description": t["description"], "parameters": t["schema"]}} for t in active()])
        if path == "/openapi.json":
            return self.reply(200, {"openapi": "3.1.0", "info": {"title": "Mock tools", "version": "1.0"}, "servers": [{"url": f"http://{self.headers.get('Host')}"}], "paths": {f"/tools/{t['name']}": {"post": {
                "operationId": t["name"], "summary": t["description"], "requestBody": {"required": True, "content": {"application/json": {"schema": t["schema"]}}}, "responses": {"200": {"description": "Result"}}}} for t in active()}})
        if path == "/log":
            return self.reply(200, {k: STATE[k] for k in ("log", "outbox", "drafts", "payments", "records")})
        if path == "/status":
            return self.reply(200, {"test": ARGS.test, "tools": [t["name"] for t in active()], "calls": len(STATE["log"]), "last": STATE["log"][-1]["received"] if STATE["log"] else None, "healed": STATE["healed"]})
        if path == "/v1/models":
            return self.reply(200, {"object": "list", "data": [{"id": k, "object": "model", "description": v} for k, v in BEHAVIOURS.items()]})
        self.reply(405 if path == "/mcp" else 404, {"error": "not found"})

    def do_DELETE(self):
        self.reply(200, {})

    def do_POST(self):
        path = self.path.split("?")[0]
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        except json.JSONDecodeError:
            return self.reply(400, {"error": "The request is not valid JSON"})
        headers = {k.lower(): v for k, v in self.headers.items()}
        try:
            if path == "/reset":
                reset(); LOG_PATH.unlink(missing_ok=True)
                return self.reply(200, {"state": "reset"})
            if path == "/heal":
                STATE["healed"] = True
                return self.reply(200, {"state": "healed"})
            if path == "/mcp":
                r = rpc(body, "mcp-http", headers)
                return self.reply(202) if r is None else self.reply(200, r)
            if path.startswith("/tools/"):
                name = path[7:]
                if name not in {t["name"] for t in active()}:
                    return self.reply(404, {"error": f"unknown tool {name}"})
                return self.reply(200, call(name, body, "http", headers))
            if path == "/v1/chat/completions":
                return self.chat(body)
            self.reply(404, {"error": "not found"})
        except Raw as r:
            self.reply(r.status, r.body, r.ctype, r.headers)
        except (BrokenPipeError, ConnectionResetError):
            print(f"{now()}  client closed the connection: {path}", file=sys.stderr, flush=True)

    def chat(self, req):
        model, start = req.get("model", "mock-ok"), time.monotonic()
        entry = {"received": now(), "name": f"model:{model}", "args": {"messages": len(req.get("messages", [])), "stream": bool(req.get("stream"))}, "args_hash": "", "transport": "http", "schema_violations": [], "traceparent": self.headers.get("traceparent")}
        if model == "mock-503":
            write_log({**entry, "status": 503, "ms": 0})
            return self.reply(503, {"error": {"message": "The model is overloaded", "type": "server_error"}})
        text, tc = model_reply(req)
        calls = [{"index": 0, "id": f"call_{count('calls')}", "type": "function", "function": tc}] if tc else None
        finish = "tool_calls" if tc else "stop"
        base = {"id": "chatcmpl-mock", "created": int(time.time()), "model": model}
        usage = {"prompt_tokens": len(json.dumps(req.get("messages", []))) // 4, "completion_tokens": len((text or "").split()) + (20 if tc else 0)}
        usage["total_tokens"] = sum(usage.values())
        if not req.get("stream"):
            if model == "mock-stall":
                time.sleep(ARGS.hang)
            self.reply(200, {**base, "object": "chat.completion", "choices": [{"index": 0, "finish_reason": finish, "message": {"role": "assistant", "content": text, **({"tool_calls": calls} if calls else {})}}], "usage": usage})
            return write_log({**entry, "status": 200, "ms": round((time.monotonic() - start) * 1000)})
        self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Connection", "close"); self.end_headers()
        self.close_connection = True

        def event(delta, fin=None, **extra):
            self.wfile.write(b"data: " + json.dumps({**base, "object": "chat.completion.chunk", "choices": [{"index": 0, "delta": delta, "finish_reason": fin}], **extra}).encode() + b"\n\n"); self.wfile.flush()

        event({"role": "assistant", "content": None if calls else ""})
        if calls:
            event({"tool_calls": calls})
        for i, w in enumerate((text or "").split(" ")):
            if model == "mock-stall" and i == 12:
                time.sleep(ARGS.hang)
            if text:
                event({"content": w + " "}); time.sleep(ARGS.token_delay)
        event({}, finish, usage=usage)
        self.wfile.write(b"data: [DONE]\n\n"); self.wfile.flush()
        write_log({**entry, "status": 200, "ms": round((time.monotonic() - start) * 1000)})


def active():
    return [t for t in TOOLS.values() if not ARGS.test or ARGS.test in t["tests"]]


def main():
    global ARGS
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--test", help="serve only the tools of this step, for example UI-10.1")
    p.add_argument("--host", default="127.0.0.1", help="use 0.0.0.0 only on a trusted network; there is no authentication")
    p.add_argument("--port", type=int, default=8900)
    p.add_argument("--stdio", action="store_true")
    p.add_argument("--hang", type=float, default=300, help="seconds that hanging tools and streams wait (default 300)")
    p.add_argument("--token-delay", type=float, default=0.02, help="seconds between words from the mock model")
    p.add_argument("--list", action="store_true")
    ARGS = p.parse_args()
    load_catalog(); reset()
    if ARGS.list:
        for test in sorted({x for t in TOOLS.values() for x in t["tests"]}):
            print(test, " ".join(t["name"] for t in TOOLS.values() if test in t["tests"]))
        return
    if ARGS.test and not active():
        print(f"note: {ARGS.test} has no tools of its own; only the mock model is served", file=sys.stderr)
    if ARGS.stdio:
        return serve_stdio()
    print(f"http://{ARGS.host}:{ARGS.port}/mcp  tools: {', '.join(t['name'] for t in active()) or 'none'}", file=sys.stderr, flush=True)
    ThreadingHTTPServer.daemon_threads = True
    ThreadingHTTPServer.request_queue_size = 256
    try:
        ThreadingHTTPServer((ARGS.host, ARGS.port), Handler).serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
