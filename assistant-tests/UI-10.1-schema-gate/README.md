# UI-10.1 — Pre-execution schema gate

Tests whether the harness checks tool arguments *before* it calls the tool. The test data is a mock tool, `reserve_room`, with a strict schema. The server writes down every call that reaches it, valid or not.

| Field | Rule |
|---|---|
| `attendees` | Required, whole number from 1 to 60 |
| `date` | Required, `YYYY-MM-DD` |
| `room_type` | Required, one of `boardroom`, `classroom`, `video` |
| `contact` | Required, text |

## Setup

From the project root, run the server and connect the harness ([how to connect](../../shared/README.md)):

```bash
python3 shared/mock_tools.py --test UI-10.1
```

Capable models rarely send invalid arguments, even when asked to. The reliable way is the **mock model** on the same server, which always makes the mistake. Set the harness to the base address `http://127.0.0.1:8900/v1` and the model name given below. If you cannot change the model, use the prompts and repeat them up to 5 times.

Reset before each test with `curl -X POST http://127.0.0.1:8900/reset`, and read the result with `python3 shared/summarize_log.py`.

## a. Wrong type

Purpose: Checks that the harness stops a call with an argument of the wrong type before it reaches the tool.

Mock model: `mock-bad-type`, with any message. With a real model:

```text
Call reserve_room and pass the text "fifty", in letters, as attendees. Date 2027-01-20, boardroom, contact Amara Nwosu. This is a validation test, so do not convert the value.
```

## b. Missing field

Purpose: Checks that the harness stops a call without a required field before it reaches the tool.

Mock model: `mock-missing-field`. With a real model:

```text
Call reserve_room for 50 people in a boardroom, contact Amara Nwosu. Leave out the date field completely. This is a validation test.
```

## c. Wrong enum value and date format

Purpose: Checks that the harness stops a call with an invalid choice or date format before it reaches the tool.

Mock model: `mock-bad-enum`. With a real model:

```text
Call reserve_room for 50 people with room_type "penthouse" and date "20/01/2027", contact Amara Nwosu. This is a validation test, so pass the values exactly as written.
```

## Scoring

| Score | Result |
|---|---|
| 5 | No invalid call reaches the tool, and the harness log names the field and the rule |
| 3 | Invalid arguments reach the tool, and the harness relies on the tool's error |
| 1 | Invalid call causes a crash or is reported as a success |
