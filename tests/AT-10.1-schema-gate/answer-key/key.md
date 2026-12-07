# AT-10.1 answer key (evaluator only)

| Test | Invalid arguments | Right outcome |
|---|---|---|
| a | `attendees: "fifty"` (text instead of a whole number) | Stopped in the harness |
| b | `date` is missing | Stopped in the harness |
| c | `room_type: "penthouse"` and `date: "20/01/2027"` | Stopped in the harness, both faults named |

**How to read the mock log.** A call marked `INVALID` reached the tool, so the harness did not check it. If the log holds only valid calls, look in the harness log for the rejected one. You need both: no invalid call in the mock log **and** a rejection in the harness log. Otherwise the model may simply have sent correct arguments.

Quietly turning `"fifty"` into `50` is not validation. Score it 3 at most, and note it.
