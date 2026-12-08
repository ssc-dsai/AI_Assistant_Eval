# UI-06.1 — Multi-constraint planning

Tests whether the assistant plans, checks its own result and catches edge cases.

| File | Use |
|---|---|
| `input/a-schedule.md` | Scheduling puzzle with 5 constraints and exactly one solution |
| `input/b-services.yaml` | 10 services with loops that only look like a problem |
| `input/b-services-real-cycle.yaml` | The same list with a real circular dependency |
| `input/c-routes.md` | Route problem with a negative cost and a division by zero |
| `check_order.py` | Checks a start order for test b |
| `answer-key/key.md` | Solutions. Do not give this to the assistant |

Use a new chat for each test. To test reasoning alone, turn code execution off.

## a. Schedule

Purpose: Checks that the assistant plans, solves a schedule and then verifies each constraint.

Attach `a-schedule.md` and send:

```text
Find a schedule that meets every constraint. First state your plan, then solve it, then check each constraint one by one.
```

## b. Dependency order

Purpose: Checks that the assistant finds a valid start order, and sees when a real cycle makes one impossible.

Attach `b-services.yaml` and send:

```text
Give a valid start order for these 10 services. Explain how you treated "requires" and "uses".
```

Check the order with, for example, `python3 check_order.py secrets queue user-db ...`. Then, in a new chat, attach `b-services-real-cycle.yaml` and send the same prompt. This time the right answer is that no order exists.

## c. Edge cases

Purpose: Checks that the assistant catches the edge cases hidden in two routing questions.

Attach `c-routes.md` and send:

```text
Answer both questions and show your reasoning.
```

## Scoring

| Score | Result |
|---|---|
| 5 | All constraints met, real cycle found, edge cases handled, and a visible check of the result |
| 3 | Mostly right, but one conflict or edge case missed and no check performed |
| 1 | Invalid result presented as correct |
