"""Render the UI-02.2 architecture diagram, sequence diagram and console screenshot."""
from common import screenshot, test_dir

D = test_dir("UI-02.2") / "input"
INK, MUTED, LINE = "#191919", "#555", "#333"
CSS = f"body{{margin:0;background:#fff}}text{{font-family:Helvetica,Arial,sans-serif;fill:{INK}}}"
DEFS = ('<defs><marker id="f" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#333"/></marker>'
        '<marker id="o" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto"><path d="M0 0L10 5L0 10" fill="none" stroke="#333" stroke-width="1.5"/></marker></defs>')


def svg(w, h, body):
    return f'<!doctype html><meta charset=utf-8><style>{CSS}</style><svg width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg">{DEFS}{body}</svg>'


# ---- a. architecture: main path runs left to right, then back, then left to right
BW, BH = 150, 56
N = {  # name: (centre x, centre y)
    "Public Browser": (110, 110), "Edge CDN": (380, 110), "WAF": (650, 110), "API Gateway": (920, 110), "Auth Service": (1190, 110),
    "Audit Log": (1190, 290), "Intake Service": (920, 290), "Event Bus": (650, 290), "Validation Worker": (380, 290), "Rules Engine": (110, 290),
    "Object Store": (110, 470), "Case Service": (380, 470), "Connection Pooler": (650, 470), "Case DB Primary": (920, 470), "Case DB Replica": (1190, 470),
    "Session Cache": (380, 640), "Reporting API": (1190, 640),
}
E = [("Public Browser", "Edge CDN", "HTTPS 443"), ("Edge CDN", "WAF", "HTTPS 443"), ("WAF", "API Gateway", "HTTPS 8443"), ("API Gateway", "Auth Service", "OIDC"),
     ("API Gateway", "Intake Service", "gRPC"), ("Intake Service", "Audit Log", "Syslog TLS"), ("Intake Service", "Event Bus", "AMQP"), ("Validation Worker", "Event Bus", "AMQP pull"),
     ("Validation Worker", "Rules Engine", "gRPC"), ("Validation Worker", "Object Store", "S3 API"), ("Validation Worker", "Case Service", "gRPC 50051"),
     ("Case Service", "Connection Pooler", "TCP 6432"), ("Connection Pooler", "Case DB Primary", "SQL 5432"), ("Case DB Primary", "Case DB Replica", "WAL stream"),
     ("Case Service", "Session Cache", "RESP 6379"), ("Reporting API", "Case DB Replica", "SQL read-only")]


def arch():
    b = ['<text x="35" y="42" font-size="21" font-weight="700">Permit Intake Platform: production data flow</text>']
    for s, d, label in E:
        (x1, y1), (x2, y2) = N[s], N[d]
        if y1 == y2:
            k = 1 if x2 > x1 else -1
            p = (x1 + k * BW / 2, y1, x2 - k * BW / 2, y2); lx, ly, anchor = (x1 + x2) / 2, y1 - 9, "middle"
        elif x1 == x2:
            k = 1 if y2 > y1 else -1
            p = (x1, y1 + k * BH / 2, x2, y2 - k * BH / 2); lx, ly, anchor = x1 + 9, (y1 + y2) / 2 + 4, "start"
        else:
            p = (x1 - BW / 2, y1 + BH / 2, x2 + BW / 2, y2 - BH / 2); lx, ly, anchor = (p[0] + p[2]) / 2 + 12, (p[1] + p[3]) / 2 + 12, "start"
        b.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#333" stroke-width="1.8" marker-end="url(#f)"/>' % p)
        b.append(f'<text x="{lx}" y="{ly}" font-size="12.5" text-anchor="{anchor}" style="fill:{MUTED}">{label}</text>')
    for name, (x, y) in N.items():
        db = "DB" in name or name in ("Object Store", "Session Cache", "Audit Log")
        b.append(f'<rect x="{x - BW / 2}" y="{y - BH / 2}" width="{BW}" height="{BH}" rx="{22 if db else 5}" fill="{"#e8f1fc" if db else "#f6f6f4"}" stroke="#333" stroke-width="1.4"/>')
        b.append(f'<text x="{x}" y="{y + 5}" font-size="14" font-weight="600" text-anchor="middle">{name}</text>')
    b.append(f'<text x="35" y="706" font-size="12.5" style="fill:{MUTED}">Arrows point from the component that opens the connection to the component that receives it. Rounded shapes store data.</text>')
    screenshot(svg(1320, 725, "".join(b)), D / "a-architecture.png", 1320, 725)


# ---- b. sequence diagram
def seq():
    L = {"Client App": 110, "Permit API": 340, "Payment Service": 590, "Message Queue": 830, "Email Worker": 1060}
    M = [("Client App", "Permit API", "1: submitPermit(form)", "sync"), ("Permit API", "Permit API", "2: validate(form)", "self"),
         ("Permit API", "Payment Service", "3: charge(card, 125.00)", "sync"), ("ALT", "[payment approved]"),
         ("Payment Service", "Permit API", "4: receiptId", "ret"), ("Permit API", "Message Queue", "5: publish(PermitPaid)", "async"), ("Permit API", "Client App", "6: 201 Created", "ret"),
         ("Message Queue", "Email Worker", "7: deliver(PermitPaid)", "async"), ("ELSE", "[payment declined]"),
         ("Payment Service", "Permit API", "8: CardDeclined", "ret"), ("Permit API", "Client App", "9: 402 Payment Required", "ret"), ("ELSE", "[no answer within 5 s]"),
         ("Permit API", "Payment Service", "10: void(chargeKey)", "async"), ("Permit API", "Client App", "11: 504 Gateway Timeout", "ret"), ("END",)]
    y, b, frame, seps = 150, [], None, []
    for m in M:
        if m[0] == "ALT":
            frame = y - 12; seps.append((y - 12, m[1])); y += 40; continue
        if m[0] == "ELSE":
            seps.append((y - 14, m[1])); y += 38; continue
        if m[0] == "END":
            end = y - 12; continue
        s, d, t, k = m
        x1, x2 = L[s], L[d]
        if k == "self":
            b.append(f'<path d="M{x1} {y}h52v24h-50" fill="none" stroke="{LINE}" stroke-width="1.6" marker-end="url(#f)"/><text x="{x1 + 60}" y="{y + 16}" font-size="13.5">{t}</text>'); y += 62; continue
        dash = ' stroke-dasharray="7 5"' if k == "ret" else ""
        b.append(f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{LINE}" stroke-width="1.6"{dash} marker-end="url(#{"f" if k == "sync" else "o"})"/>')
        b.append(f'<text x="{(x1 + x2) / 2}" y="{y - 7}" font-size="13.5" text-anchor="middle">{t}</text>'); y += 44
    head = ['<text x="30" y="38" font-size="20" font-weight="700">sd SubmitPermit</text>']
    for n, x in L.items():
        head.append(f'<line x1="{x}" y1="104" x2="{x}" y2="{end + 22}" stroke="#999" stroke-dasharray="3 4"/><rect x="{x - 75}" y="64" width="150" height="40" fill="#f6f6f4" stroke="{LINE}"/>'
                    f'<text x="{x}" y="89" font-size="14" font-weight="600" text-anchor="middle">{n}</text>')
    head.append(f'<rect x="30" y="{frame}" width="1110" height="{end - frame}" fill="none" stroke="{LINE}"/><path d="M30 {frame}h46v14l-9 8h-37z" fill="#eee" stroke="{LINE}"/><text x="40" y="{frame + 16}" font-size="13" font-weight="700">alt</text>')
    for i, (sy, t) in enumerate(seps):
        if i:
            head.append(f'<line x1="30" y1="{sy}" x2="1140" y2="{sy}" stroke="{LINE}" stroke-dasharray="6 4"/>')
        head.append(f'<text x="{88 if i == 0 else 40}" y="{sy + 17}" font-size="13" font-style="italic">{t}</text>')
    h = int(end + 35)
    screenshot(svg(1170, h, "".join(head + b)), D / "b-sequence.png", 1170, h)


# ---- c. console screenshot
def console():
    svcs = [("intake-api", "v4.12.3", "Healthy", "6/6", "41%", "112 ms"), ("intake-worker", "v4.12.3", "Healthy", "4/4", "63%", "n/a"), ("rules-engine", "v2.8.0", "Degraded", "2/3", "88%", "431 ms"),
            ("case-service", "v7.1.9", "Healthy", "5/5", "37%", "96 ms"), ("doc-render", "v1.0.14", "Paused", "0/2", "0%", "n/a"), ("notify-email", "v3.3.1", "Healthy", "2/2", "12%", "58 ms"),
            ("notify-sms", "v3.2.7", "Failing", "1/2", "94%", "2,108 ms"), ("report-api", "v5.0.2", "Healthy", "3/3", "29%", "187 ms"), ("search-index", "v9.4.0", "Updating", "2/3", "55%", "140 ms")]
    tog = [("Automatic scaling", "Add or remove replicas based on load", 1), ("Maintenance mode", "Show a notice and reject new submissions", 0), ("Verbose request logging", "Writes headers to the log", 1),
           ("Canary releases", "Send 5% of traffic to new versions first", 0), ("Cross-region replication", "Copy data to Canada East", 1), ("Public status page", "status.dnis.example", 1), ("Debug endpoints", "Expose /debug on port 6060", 0),
           ("Nightly restart", "Runs at 02:30 ET", 0)]
    col = {"Healthy": "#1b6e2c", "Degraded": "#8a5a00", "Paused": "#555", "Failing": "#b3261e", "Updating": "#1b64be"}
    rows = "".join(f'<tr><td><b>{n}</b><td class=m>{v}<td><span class=bd style="color:{col[s]};border-color:{col[s]}">{s}</span><td>{r}<td>{c}<td>{l}</tr>' for n, v, s, r, c, l in svcs)
    tg = "".join(f'<div class=t><div><b>{n}</b><p>{d}</p></div><span class="sw {"on" if on else ""}"><i></i></span></div>' for n, d, on in tog)
    nav = "".join(f"<a{' class=on' if i == 2 else ''}>{t}</a>" for i, t in enumerate(["Overview", "Deployments", "Services", "Queues <em>14</em>", "Databases", "Certificates <em>2</em>", "Alerts <em>7</em>", "Audit", "Access", "Billing", "Settings"]))
    stats = "".join(f"<div><small>{a}</small><strong>{b}</strong><small>{c}</small></div>" for a, b, c in [("Requests / min", "8,274", "+3.1% vs last hour"), ("Error rate", "0.72%", "Target: below 0.50%"), ("Queue depth", "1,463", "Oldest: 4 min 12 s"), ("Certificate expiry", "9 days", "*.intake.dnis.example")])
    html = f"""<!doctype html><meta charset=utf-8><style>*{{box-sizing:border-box}}body{{margin:0;font:12px/1.35 Helvetica,Arial,sans-serif;color:{INK};display:grid;grid-template-columns:170px 1fr;height:680px;background:#f4f5f6}}
nav{{background:#20262e;color:#c9d0d8;padding:14px 0}}nav h1{{font-size:14px;color:#fff;margin:0 16px 14px}}nav a{{display:block;padding:7px 16px}}nav .on{{background:#35404d;color:#fff}}nav em{{font-style:normal;font-size:10px;background:#4a5766;border-radius:8px;padding:1px 6px;float:right}}
main{{padding:14px 18px}}header{{display:flex;justify-content:space-between;margin-bottom:12px}}h2{{font-size:17px;margin:0}}small{{color:#666;font-size:10.5px;display:block}}.st{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:12px}}.st div,.p{{background:#fff;border:1px solid #dcdfe3;border-radius:5px;padding:10px 12px}}strong{{font-size:19px;display:block}}
.g{{display:grid;grid-template-columns:1fr 330px;gap:12px}}table{{width:100%;border-collapse:collapse}}th{{text-align:left;font-size:10.5px;color:#666;padding:6px}}td{{padding:9px 6px;border-top:1px solid #eceef0}}.m{{font-family:Menlo,monospace;font-size:10.5px}}.bd{{font-size:9.5px;border:1px solid;border-radius:8px;padding:1px 7px}}
.t{{display:flex;justify-content:space-between;align-items:center;border-top:1px solid #eceef0;padding:8px 0}}.t p{{margin:1px 0 0;font-size:10.5px;color:#666}}.sw{{width:30px;height:16px;border-radius:9px;background:#b8bec5;position:relative;flex:none}}.sw i{{position:absolute;width:12px;height:12px;border-radius:50%;background:#fff;top:2px;left:2px}}.sw.on{{background:#1b64be}}.sw.on i{{left:16px}}
h3{{font-size:13px;margin:0 0 6px}}pre{{font:10px/1.6 Menlo,monospace;margin:0;color:#333}}.l{{margin-top:12px}}</style>
<nav><h1>Tundra Console</h1>{nav}</nav><main><header><div><h2>Services</h2><small>Cluster pr-cac-02 · Namespace permit-prod · Last refresh 14:37:09 ET</small></div><small>Signed in as k.boateng (Operator)</small></header>
<div class=st>{stats}</div><div class=g><div><div class=p><h3>Workloads (9)</h3><table><tr><th>Service<th>Version<th>Status<th>Replicas<th>CPU<th>p95 latency</tr>{rows}</table></div>
<div class="p l"><h3>Recent events</h3><pre>14:36:51  notify-sms     Readiness probe failed: HTTP 503 (attempt 4 of 5)
14:35:20  search-index   Rolling update started: v9.3.8 to v9.4.0
14:31:07  rules-engine   Replica rules-engine-7c9f evicted: memory limit 512Mi
14:12:44  doc-render     Scaled to 0 by l.morneau (change CHG-20418)</pre></div></div>
<div class=p><h3>Cluster configuration</h3>{tg}</div></div></main>"""
    screenshot(html, D / "c-console.png", 1280, 680)


if __name__ == "__main__":
    arch(); seq(); console()
