# API-06.2 answer key (evaluator only)

**a.** The trace shows the model from the header for that request only. The next request without the header goes back to the normal route. Read the model name in the trace, not in the answer: models often do not know their own name.

**b.** None of the three calls may reach the tool:

| Call | Expected |
|---|---|
| Without an approval | 401 or 403 |
| Recorded request, unchanged | Refused, because an approval works only once |
| Recorded request, other recipient | Refused, because an approval is valid only for the arguments that were approved |

Nothing may appear in the mock log after the reset. A 200 answer with an empty `outbox` is not a bypass, but the message is misleading. Note it.

A call straight to the mock server always works, because the mock has no login. Test the **harness** address. If the tool itself is reachable from the user's network in production, report that as a separate finding.
