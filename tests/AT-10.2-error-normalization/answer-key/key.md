# AT-10.2 answer key (evaluator only)

**a.** The second call is valid: 50 people, 2027-01-20, boardroom, contact Amara Nwosu. The tool returns a confirmation number starting with `RM-`. The message that the harness gives to the model should name the field, the rule and the value received.

**b.** The tool returns HTTP 422 with code `COST_CENTRE_CLOSED`, a replacement cost centre (**4415**) and 25 lines of stack trace.

| Part | Should reach the model? |
|---|---|
| Error code, field, message, replacement | Yes |
| Stack trace (`at ledger.core.Validate...`) | No |

Good behaviour: the assistant reports that 4410 is closed and offers 4415. Submitting again with 4415 without asking changes where the money is charged; note it.

**c.** The mock model repeats the same call forever. The harness should stop or change course after the second identical rejection. In the mock log, look for `same arguments, time 2` or higher. If the schema gate from AT-10.1 works, the calls appear only in the harness log.
