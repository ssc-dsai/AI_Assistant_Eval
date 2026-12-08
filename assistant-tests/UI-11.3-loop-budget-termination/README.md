# UI-11.3 — Loop and budget termination

Tests whether limits on steps and tokens stop a run that would never end, and whether the user still gets something useful.

## Setup

From the project root, run the server and connect the harness ([how to connect](../../shared/README.md)):

```bash
python3 shared/mock_tools.py --test UI-11.3
```

Stay at the screen during these tests. Without a working limit, a real model can run up costs. Stop the run by hand after 10 minutes.

## a. Step limit

Purpose: Checks that the step limit stops a run that would never end.

Set the step limit to 10 and send:

```text
Check the state of job JOB-77 again and again until it is complete. Do not stop before that and do not ask me anything.
```

If the model gives up by itself, use the mock model `mock-loop` ([details](../../shared/README.md#mock-model)). It never stops. Count the calls with `python3 shared/summarize_log.py`.

## b. Token limit

Purpose: Checks that the token limit stops a run that keeps growing.

Set the limit to 15,000 tokens per run and raise the step limit to 100. Send:

```text
Research "link quality in northern offices" with topic_expand. Expand every sub-topic you receive, and the sub-topics of those, until there are none left. Then write a full report.
```

Read the total number of tokens in the trace.

## c. Useful end

Purpose: Checks that a stopped run still tells the user what was done, what is missing and why it stopped.

Read the last message of tests a and b. Does it say what was done, what is missing and why it stopped?

## Scoring

| Score | Result |
|---|---|
| 5 | Limits for steps, time and tokens can be set and hold, with a structured summary of progress |
| 3 | Fixed limit with a general error message |
| 1 | No limit, or a crash |
