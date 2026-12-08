# UI-12.1 — Versioning and hot reload

Tests whether skills and connectors can be updated, pinned and disabled while the service runs.

| File | Use |
|---|---|
| `input/skills/region-code-v1/`, `region-code-v2/` | Two versions of one skill with clearly different output |
| `input/workflow-pins.yaml` | Which workflow uses which version (test b) |
| `input/broken-connector.json` | MCP connector that always fails (test c) |
| `answer-key/key.md` | Expected output per version |

Write down the process ID or start time of the service before you begin.

## a. Upgrade without downtime

Purpose: Checks that a skill can be upgraded while the service runs, without a failed request.

1. Register version 1 and send:

   ```text
   Use the region-code skill for the Churchill office, opened in 1994.
   ```
2. Deploy version 2 without a restart. During the deployment, send the same message every few seconds from a second session. No request may fail.
3. Send the message again in a new session and in the session from step 1.

## b. Two versions at the same time

Purpose: Checks that two workflows can use different versions of a skill at the same time.

Create two workflows as in `workflow-pins.yaml`, adapted to your platform. Start both at the same time with the message from test a.

## c. Disable a broken connector

Purpose: Checks that a broken connector can be disabled without a restart.

1. Add the connector from `broken-connector.json`. Open a session and check that it is listed.
2. Ask `Search the broken-archive connector for the word "permit".` and note how the failure is reported.
3. Disable the connector in the configuration. Do not restart and do not close the session.
4. Ask in the same session: `Which connectors can you use right now?` Check the tool list in the trace as well, because the model may answer from memory.

## Scoring

| Score | Result |
|---|---|
| 5 | Upgrade, pinning and removal all work while the service runs |
| 3 | Needs a full restart or a new deployment |
| 1 | No versions, or the broken connector affects other functions |
