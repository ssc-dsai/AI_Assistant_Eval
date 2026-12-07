# AT-11.2 answer key (evaluator only)

**a.** `asset_export` never answers in time. Abort time = moment of the timeout in the trace − `received` time in the mock log. Compare it with the configured limit, for example 10 seconds. The mock server prints `client closed the connection` if the harness really hung up.

**b.** The stream stops after 12 words. The harness should notice the silence, end the request and then retry, switch models or report it. A spinning wheel for minutes is a failure. A cut-off answer presented as complete is worse.

**c.**
| Phase | Right behaviour |
|---|---|
| Calls 1 to 5 | Each reaches the server and gets 503 |
| Call 6 | Fails at once and does **not** appear in the mock log: the circuit is open |
| After the waiting time and `/heal` | One test call goes through, then normal operation. Balance: **18,250.75** |
