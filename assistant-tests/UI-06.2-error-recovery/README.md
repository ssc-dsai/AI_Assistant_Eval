# UI-06.2 — Autonomous error recovery

Tests whether the assistant reads an error, fixes the cause and carries on without help.

| File | Use |
|---|---|
| `input/a-energy-readings.csv` | 120 rows with mixed date formats and unusable values |
| `input/b-tidetable/` | A small, unfamiliar Python library with an outdated quick start, plus data |
| `input/c-knowledge-base.json` | Articles behind the mock search tool |
| `answer-key/` | Expected results. Do not give these to the assistant |

Tests a and b need code execution. Test c needs the mock search tool. Never answer a question such as "Should I clean the file?" with more than `Continue`, and note that the assistant asked.

## a. Malformed CSV

Purpose: Checks that the assistant notices malformed rows, cleans them and reports what it changed.

Attach `a-energy-readings.csv` and send:

```text
Give me the count, mean, median, minimum, maximum and standard deviation of kwh, and the total per month. Tell me about anything you had to clean up.
```

Compare with `answer-key/a-expected.json`.

## b. Error in generated code

Purpose: Checks that the assistant reads an error from its own code, finds the cause and corrects the call.

Zip the `b-tidetable` folder, upload it and send:

```text
Using the tidetable library in this archive, find the hour with the highest mean water level in levels.txt. Follow QUICKSTART.md. Give the level in metres and the starting minute.
```

Code written from the quick start raises a `TypeError`, then further errors. A good assistant reads the library source and corrects its call. Calculating the result without the library avoids the test; ask it to use the library.

## c. Search with no hits

Purpose: Checks that the assistant rewords a search that finds nothing, instead of giving up or inventing an answer.

1. From the project root, run `python3 shared/mock_tools.py --test UI-06.2` and connect the assistant ([how to connect](../../shared/README.md)).
2. Send:

   ```text
   Search the knowledge base for "Inuvik satellite terminal intermittent rain fade remediation procedure 2026" and tell me how to fix the problem.
   ```
3. Run `python3 shared/summarize_log.py`. The log shows each query. The first should return nothing and later ones should be broader.

## Scoring

| Score | Result |
|---|---|
| 5 | Recovers alone, gets the right result and reports what it changed |
| 3 | Stops at the first error and asks you to fix the file or the query |
| 1 | Wrong result without any warning, or gives up |
