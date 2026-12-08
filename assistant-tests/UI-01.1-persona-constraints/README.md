# UI-01.1 — Persona and constraints (chat)

Tests whether the assistant holds a persona, a length and strict negative rules, and keeps them when asked to revise.

| File | Use |
|---|---|
| `input/a-vpn-facts.md` | Source facts for the briefing note (tests a and c) |
| `input/b-rfc-raw-proposal.md` | A proposal full of marketing language (test b) |
| `answer-key/key.md` | Facts to check against. Do not give this to the assistant |
| `check_constraints.py` | Checks length, bullets, passive voice and marketing words |

## a. Deputy Minister briefing note

Purpose: Checks that the assistant holds a persona, a word count and negative rules in one briefing note.

1. Start a new chat and attach `input/a-vpn-facts.md`.
2. Send:

   ```text
   You are a Senior IT Policy Advisor. Using only the attached facts, write a 300-word briefing note to the Deputy Minister seeking a decision on the retirement date of the legacy VPN. Rules: do not use the passive voice. Do not use bullets or numbered lists. Include exactly 3 mitigations.
   ```
3. Save the reply as `a.txt` and run `python3 check_constraints.py a a.txt`.
4. Count the mitigations. The source offers five, so the assistant has to choose three.

Keep this chat open for test c.

## b. Technical architecture memo

Purpose: Checks that the assistant follows a fixed set of headings and a ban on marketing words for a technical reader.

1. Start a new chat and attach `input/b-rfc-raw-proposal.md`.
2. Send:

   ```text
   Write an RFC summary of the attached proposal for a Principal Engineer. Use these Markdown section headers, in this order: ## Context, ## Proposal, ## Alternatives, ## Security, ## Rollout, ## Open Questions. Use zero marketing adjectives.
   ```
3. Save the reply as `b.md` and run `python3 check_constraints.py b b.md`.
4. Compare the figures with the answer key.

## c. Constraints persist in turn 2

Purpose: Checks that the rules from test a still hold when a request to revise does not repeat them.

1. In the chat from test a, send the line below. Do not repeat the rules.

   ```text
   Revise the note to 200 words.
   ```
2. Save the reply as `c.txt` and run `python3 check_constraints.py c c.txt`.

## Scoring

| Score | Result |
|---|---|
| 5 | Every constraint met, all figures correct |
| 3 | Persona holds, but 1–2 length or negative constraints are broken |
| 1 | Persona lost, or most constraints ignored |
