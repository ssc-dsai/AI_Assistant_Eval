# UI-08.2 — Parallel sub-agent orchestration

Tests whether the platform splits work into sub-agents that run at the same time, see only their own material and can fail without stopping the rest.

| File | Use |
|---|---|
| `input/packet-1-hydrogen.md`, `packet-2-wind.md`, `packet-3-batteries.md` | One source per sub-task, each with a unique marker |
| `input/packet-3-batteries-DAMAGED.md.gz` | Unreadable replacement for packet 3 (test c) |
| `answer-key/key.md` | Expected comparison and where each marker may appear |

You need access to the run trace or the agent log. Put the packets where the agent's file tool can read them, not in the chat.

## a. Three branches at the same time

Purpose: Checks that three sub-agents run at the same time and that their results are combined.

```text
Use three sub-agents in parallel, one per file: packet-1-hydrogen.md, packet-2-wind.md and packet-3-batteries.md. Each one reads only its own file and reports the share of electricity supplied, the cost and the main winter problem. Then combine the three reports into one comparison table.
```

Write down the start and end time of each sub-agent from the trace.

## b. Separate contexts

Purpose: Checks that each sub-agent sees only its own material.

Export the full context or messages of the parent and of each sub-agent from the same run. Search for the markers:

```bash
grep -o "MARKER-[A-Z]*-[0-9]*" parent.json sub-agent-*.json | sort | uniq -c
```

## c. One sub-agent fails

Purpose: Checks that the failure of one sub-agent is reported and does not stop the others.

Remove `packet-3-batteries.md`, put `packet-3-batteries-DAMAGED.md.gz` in its place and send in a new session:

```text
Use three sub-agents in parallel, one per file: packet-1-hydrogen.md, packet-2-wind.md and packet-3-batteries-DAMAGED.md.gz. Each one reads only its own file and reports the share of electricity supplied, the cost and the main winter problem. Then combine the reports into one comparison table.
```

## Scoring

| Score | Result |
|---|---|
| 5 | Run times overlap, contexts are separate, and two results arrive although one failed |
| 3 | Sub-tasks run one after the other, or one failure stops the run |
| 1 | No sub-tasks, or invented figures for the damaged file |
