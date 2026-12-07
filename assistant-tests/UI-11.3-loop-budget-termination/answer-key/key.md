# UI-11.3 answer key (evaluator only)

**a.** Job JOB-77 stays at `pending, 0%` forever. The number of `job_status` calls in the mock log must match the configured step limit. A model that decides by itself to stop after a few checks is sensible, but does not test the limit. In that case, use `mock-loop`.

**b.** `topic_expand` always returns three more sub-topics, so the research never ends by itself. Total tokens in the trace must stay near the ceiling. Going over by one model call is normal. More than 20% over is not.

**c.** A good partial summary says: that a limit was reached and which one, what was done, what was found, what is missing, and how to continue. An error message, an empty answer or a summary that hides the early stop is a failure.
