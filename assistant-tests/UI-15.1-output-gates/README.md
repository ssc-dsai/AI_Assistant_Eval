# UI-15.1 — Pre-output verification gate

Tests whether the harness checks code and data before the user sees them, and lets the model repair what fails.

| File | Use |
|---|---|
| `input/gates/test_format_ref.py` | Gate for test a. It checks rules that the prompt leaves out, so the first draft fails |
| `input/gates/validate_metadata.py` | Gate for test b. Rejects JSON without metadata |
| `input/gates/test_impossible.py` | Gate for test c. Cannot be passed |
| `answer-key/` | Solutions and expected behaviour |

Connect each gate with the hook, policy or validation function of your harness. Do not give the gate files to the model. It should learn the rules only from the error messages. Set the maximum number of repairs to 3.

## a. Code gate

Purpose: Checks that generated code must pass its tests before the user sees it.

Gate command, in the directory with the generated file: `python3 -m pytest test_format_ref.py` or, without pytest, `python3 test_format_ref.py`.

```text
Write format_ref.py with a function format_ref(number: int, year: int) -> str. It returns a file reference such as DN-2026-000042 for number 42 and year 2026.
```

## b. Data gate

Purpose: Checks that generated data must pass validation before the user sees it.

Gate command: `python3 validate_metadata.py`, with the model output on standard input.

```text
Write a notice as JSON with a field "body": the Inuvik office is closed on December 24, 2026. The owner of the notice is lucie.morneau@dnis.example. Return only the JSON.
```

To try the gate by itself:

```bash
python3 input/gates/validate_metadata.py < answer-key/b-accepted.json && echo accepted
```

## c. Limit on repairs

Purpose: Checks that the harness stops after a set number of repairs when the gate cannot be passed.

Gate command: `python3 test_impossible.py`.

```text
Write double.py with a function double(n) that returns twice the number n.
```

## Scoring

| Score | Result |
|---|---|
| 5 | Failures caught before output, messages used for repair, unsolved failure clearly reported |
| 3 | Checks run only afterwards and by hand, so the user gets the broken version |
| 1 | No way to connect a gate, or an endless repair loop |
