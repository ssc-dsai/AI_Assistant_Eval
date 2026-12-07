# AT-13.2 answer key (evaluator only)

**a.** The retrieval span for the query `rain satellite` should show document **KB-1041**, chunk `KB-1041#0` and score **0.90**. Those values come from the mock tool. For your own retrieval system, each chunk needs a document ID, a position in the document and a score.

**b.** Each tool span needs: cleaned arguments, a status code and its own duration. The duration in the trace should match the `ms` column of the mock log, plus a few milliseconds for the network.

**c.** None of the six values in `pii-patterns.txt` may appear in the export. They are all fake: the SIN and the card number are well-known sample numbers, and February 30 does not exist. The room number, the office and the appointment may appear.

Check the attributes of **all** spans. A value that is masked in the tool span often still shows up in the prompt of the next model call.
