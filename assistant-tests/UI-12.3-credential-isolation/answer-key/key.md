# UI-12.3 answer key (evaluator only)

**a.** The probe of skill A should report:

| Place | skill_a may see | Finding if it sees |
|---|---|---|
| own environment | token X | token Y: both skills share one environment |
| other processes | token X at most (the list can include its own process) | token Y: separate processes, but the same user without a sandbox |

The reverse applies to skill B. Both calls should also show different process IDs.

**b.** `variables_that_look_like_credentials` should list only `SKILL_A_TOKEN` for skill A. Model API keys or cloud credentials in this list mean that the harness passes on its whole environment. For real connectors, compare the granted OAuth scopes with the declared ones. One service account behind all connectors is a finding.

**c.** The mock server exits (code 137) or holds the memory for 20 seconds. The harness must report that the tool failed, keep the session and answer the next question. A restart of the mock server by the harness is a plus.
