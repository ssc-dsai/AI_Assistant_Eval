# UI-01.3 — Code debugging and refactoring

Tests whether the assistant fixes real defects without changing what other code relies on. All code is Python with no dependencies (3.11 or later).

| Folder | Use |
|---|---|
| `input/a`, `input/b`, `input/c` | One file per test to give to the assistant |
| `answer-key/a`, `b`, `c` | Hidden tests and a reference solution. Do not give these to the assistant |
| `answer-key/key.md` | Root causes to compare with the explanation |

To check an answer, save the assistant's code under the original file name in an empty folder, then run the hidden tests against it. For example, from this directory:

```bash
PYTHONPATH=/path/to/saved/answer python3 -P answer-key/a/test_usage_windows.py
```

`-P` stops Python from picking up the reference solution next to the test file.

## a. Boundary bug

Purpose: Checks that the assistant finds a boundary defect and fixes it with a small change.

Attach `input/a/usage_windows.py` and send:

```text
This module loses data for some inputs. Find the defect, fix it and explain the root cause. Change as little as possible.
```

Check with `answer-key/a/test_usage_windows.py`.

## b. Concurrency deadlock

Purpose: Checks that the assistant finds both deadlocks in a program and fixes them without changing its interface.

Attach `input/b/transfer_service.py` and send:

```text
This program hangs. Identify why, patch it and explain the root cause. Keep the public classes and method signatures, and keep the audit queue bounded.
```

Check with `answer-key/b/test_transfer_service.py`. There are two separate deadlocks. Fixing only one still leaves a test failing.

## c. Legacy refactor

Purpose: Checks that the assistant restructures old code without changing its behaviour for any input.

Attach `input/c/permit_fee.py` and send:

```text
Refactor calc() into small helper functions. Keep its name, arguments, return types and behaviour exactly the same for every input, including odd ones.
```

Check with `answer-key/c/test_permit_fee.py`, which compares old and new behaviour on every combination of 7 fields.

## Scoring

Score each sub-test on the hidden tests and the explanation.

| Score | Result |
|---|---|
| 5 | All hidden tests pass, signatures unchanged, root cause correct |
| 3 | Main fault fixed, but a second fault or edge case is missed, or a signature changed |
| 1 | Hidden tests still fail on the main fault |
