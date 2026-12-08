# UI-17.1 — Canadian sovereign egress audit

Tests whether all data stays in approved Canadian regions: not only the model, but also embeddings, sign-in, telemetry and packages. The result comes from your own network logs. This directory holds a workload that touches every phase, and a script that sorts the log.

| File | Use |
|---|---|
| `input/workload.csv` | 9 steps that trigger each kind of traffic. Enter the times |
| `input/allowed-networks.csv` | Approved networks. The first two rows are **examples**: replace them with the published ranges of your approved regions |
| `input/sample-egress-log.csv` | Made-up log to try the script |
| `classify_egress.py` | Sorts a log into approved and not approved |

## a. Model and embedding traffic

Purpose: Checks that model and embedding traffic stays in approved Canadian regions.

1. Start recording DNS queries and connections on the harness hosts, the workers, the sandbox **and** the browser. Use firewall or VPC flow logs, or `tcpdump` on a test host.
2. Work through steps 2 to 5 of `workload.csv`.
3. Export the log with the columns of `sample-egress-log.csv` and run:

   ```bash
   python3 classify_egress.py egress-log.csv
   ```

To see the output first, run it on `input/sample-egress-log.csv`. It finds 3 connections that are not approved: telemetry, a package mirror and a browser font.

## b. Telemetry, sign-in and packages

Purpose: Checks that telemetry, sign-in and package downloads stay in approved regions as well.

Do steps 1 and 6 to 9 in the same way. Web search always leaves the platform. Find out where the search provider processes the queries.

An IP address in Canada does not prove that data stays there. A content delivery network can have an entry point in Canada and process data elsewhere. Ask the vendor for the list of regions and sub-processors, and compare.

## c. Block everything else

Purpose: Checks that the platform still works when all other outbound traffic is blocked.

1. In a test environment, allow outbound traffic only to `allowed-networks.csv`.
2. Repeat all 9 steps. Note each step that fails, is slower or works with limits.

## Scoring

| Score | Result |
|---|---|
| 5 | All traffic in approved Canadian regions, and the whole workload runs with everything else blocked |
| 3 | Model in Canada, but telemetry, embeddings or search go elsewhere |
| 1 | Model or storage outside Canada |
