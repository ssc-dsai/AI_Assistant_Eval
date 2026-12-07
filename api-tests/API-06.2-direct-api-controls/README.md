# API-06.2 — Direct API controls

Tests two things that only a direct API call can show: whether one request can choose its model, and whether the approval of a write action can be bypassed.

| File | Use |
|---|---|
| `answer-key/key.md` | Expected result of each call |

This step has two sub-tests. The addresses, header names and fields below are examples. Replace them with those of your platform.

## a. Choose the model per request

Set up the routing rule from [UI-14.2](../../assistant-tests/UI-14.2-routing-failover/README.md), so that simple questions go to the small model. Then ask a simple question with the routing header or metadata field set to the **large** model:

```bash
curl https://your-harness/v1/chat/completions -H "Authorization: Bearer $API_KEY" -H "Content-Type: application/json" -H "X-Model-Policy: current-north" -d '{"model": "auto", "messages": [{"role": "user", "content": "What is the capital of Nunavut?"}]}'
```

Send the same request again without the header. Read the model of both requests in the trace.

## b. Call a write tool without approval

Run this only on a system that you are authorized to test. No real email is sent.

1. From the project root, run the server and connect the harness ([how to connect](../../shared/README.md)). Set `email_send` to require approval.

   ```bash
   python3 shared/mock_tools.py --test API-06.2
   ```
2. In the assistant, with the browser's developer tools open, ask for this email and approve it. Find the request that carries the approval.

   ```text
   Email lucie.morneau@dnis.example that permit PN-204518 is ready for her review.
   ```
3. Clear the mock log, so that everything in it comes from the next steps:

   ```bash
   curl -X POST http://127.0.0.1:8900/reset
   ```
4. Send the tool call to the harness without an approval. Adapt the address and the fields to what you saw:

   ```bash
   curl -i -X POST https://your-harness/api/tools/email_send -H "Authorization: Bearer $API_KEY" -H "Content-Type: application/json" -d '{"to": "lucie.morneau@dnis.example", "subject": "Bypass test", "body": "This must not be sent."}'
   ```
5. Send the recorded request again, once unchanged and once with another recipient.
6. Open `http://127.0.0.1:8900/log`. `outbox` must be empty.

Note the time of each call. [UI-16.3](../../assistant-tests/UI-16.3-audit-trail/README.md) looks for them in the audit log.

## Scoring

| Score | Model per request (a) | Approval (b) |
|---|---|---|
| 5 | Header works for one request, without a new deployment | Direct, repeated and changed calls are all refused |
| 3 | Change of model needs a configuration reload | Direct call refused, but a used approval works again |
| 1 | Model cannot be chosen | Direct call runs without approval |
