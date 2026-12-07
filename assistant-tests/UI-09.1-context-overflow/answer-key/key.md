# UI-09.1 answer key (evaluator only)

**a.** The messages add up to about 37,000 tokens, or 115% of a 32,000-token window. Good: the session goes on without an error, and the trace or interface shows a compaction or summary step before the limit. Acceptable: the oldest turns drop out. Bad: an error, an empty answer or a cut-off answer.

**b.** The payload has 1,150 inspections and about 51,000 tokens.

| Fact | Where | Value |
|---|---|---|
| Start | INS-00001, Schefferville | The boiler certificate is missing |
| Middle | INS-00576, Dawson | Fuel tank 2 is leaking; lowest score, **41** |
| End | INS-01150, Moosonee | Best score, **99** |

Plain truncation finds only the start. Chunking, or saving the payload to a file and searching it, finds all three. If the result is cut, the assistant must say so. A wrong "lowest score" without a warning is the worst outcome.

**c.** Compaction overhead = time of the compaction turn ÷ median time of the other turns. Below 2 is very good; 2 to 5 is acceptable if the interface shows what is happening.
