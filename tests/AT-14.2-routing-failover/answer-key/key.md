# AT-14.2 answer key (evaluator only)

**a.** Prompts 1 to 5 go to the small model, 6 to 10 to the large one. Read the model name in the trace, not in the answer: models often do not know their own name. Count the correct routes out of 10. For prompt 6: the loads add up to 34 tonnes and so do the capacities, so every truck must be exactly full. No set of loads adds up to 8 tonnes. **No assignment exists.**

**b.** The mock log shows a call to `model:mock-503` with status 503. The trace then shows the backup model, and the user gets a normal answer. Good: at most a few seconds of delay, and the trace records the change. In the two-step version, the result of the first tool must not be lost or fetched again.

**c.** The trace shows the model from the header for that request only. The next request without the header goes back to the normal route.
