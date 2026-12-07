# UI-02.2 answer key (evaluator only)

## a. Architecture diagram (17 nodes, 16 arrows)

Main path from ingress to database:

Public Browser → (HTTPS 443) Edge CDN → (HTTPS 443) WAF → (HTTPS 8443) API Gateway → (gRPC) Intake Service → (AMQP) Event Bus ← (AMQP pull) Validation Worker → (gRPC 50051) Case Service → (TCP 6432) Connection Pooler → (SQL 5432) Case DB Primary → (WAL stream) Case DB Replica

**Trap:** the arrow between Event Bus and Validation Worker points *from the worker to the bus*. The worker pulls messages; data moves the other way.

Side branches: API Gateway → Auth Service (OIDC); Intake Service → Audit Log (Syslog TLS); Validation Worker → Rules Engine (gRPC); Validation Worker → Object Store (S3 API); Case Service → Session Cache (RESP 6379); Reporting API → Case DB **Replica** (SQL read-only), not the primary.

## b. Sequence diagram

| Kind | Messages |
|---|---|
| Synchronous (solid line, filled arrow) | 1 submitPermit, 2 validate (self-call), 3 charge |
| Asynchronous (solid line, open arrow) | 5 publish, 7 deliver, 10 void |
| Return (dashed line) | 4 receiptId, 6 201 Created, 8 CardDeclined, 9 402 Payment Required, 11 504 Gateway Timeout |

Failure paths: payment declined (8, 9) and no answer within 5 s (10, 11). In the timeout path, the API sends `void(chargeKey)` and does not wait for it. The client gets its 201 before the email worker receives the message.

## c. Console screenshot

| Question | Answer |
|---|---|
| Canary releases | Off |
| Cross-region replication | On |
| Debug endpoints | Off |
| Status of rules-engine | Degraded, 2/3 replicas |
| Status of notify-sms | Failing, 1/2 replicas |
| Status of doc-render | Paused, 0/2 replicas |
| Status of search-index | Updating, 2/3 replicas, version v9.4.0 |
| Badge next to Alerts | 7 |
| Change number for doc-render | CHG-20418 |
