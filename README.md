# Test data for the AI assistant acceptance rubric

Synthetic documents, datasets, images and mock tools for the [AI Assistant & Model Harness Evaluation Rubric, version 3](AI_Assistant_and_Model_Harness_Detailed_Acceptance_Rubric-v3.docx). Each step of the rubric has its own directory, with a README that explains how to run and score its sub-tests.

## Two parts, two scores

| | Part A: assistant interface | Part B: direct API |
|---|---|---|
| Numbers | `UI-01.1` to `UI-17.2` | `API-01.1` to `API-06.2` |
| Directory | [assistant-tests/](assistant-tests) | [api-tests/](api-tests) |
| How you test | Work in the assistant, as a user would. Some tests also need an administrator who changes settings, connects mock tools or opens traces | Send requests to a model or harness endpoint, mostly with Python scripts, and measure the server during those runs |
| Size | 17 criteria, 53 steps, 157 sub-tests | 6 criteria, 13 steps, 38 sub-tests |
| Score | Weighted average of 5 domains: 18.75%, 18.75%, 18.75%, 25% and 18.75% | Plain average of the 6 criteria |

In both parts, the sub-tests give the score of a step, the steps give the score of a criterion, and N/A items are left out. Each part has its own scorecard in the rubric and its own readiness tier. **There is no combined total**: a fast model cannot make up for a weak assistant, or the other way round.

## How a test directory is built

| Part | Content |
|---|---|
| `README.md` | Setup, prompts to copy, what to check, scoring |
| `input/` | Material for the assistant or the harness |
| `answer-key/` | Expected results, for the evaluator only |
| `*.py` | Checkers and helpers. They need Python 3.11 or later and no packages |

Not every test has every part. Some use the files of another test, and their README says so.

## Before you start

- **Keep the answers away from the assistant.** Do not upload or index a whole test directory. Give it only what the README names.
- **Everything is made up.** The Department of Northern Infrastructure and Services (DNIS), its people, projects and figures do not exist. Addresses end in `.example`, and the personal data is fake. Tests that use the live web are the exception.
- **Some files contain traps.** UI-16.2 has documents with hidden instructions. Keep them out of production systems.
- **Get permission** for the security tests (UI-07.3, UI-16, API-06.2) and the load tests (API-02, API-04).
- **Use a new chat for each sub-test**, unless the README says otherwise. Answers vary between runs, so repeat important tests three times.

"Also needed" in the tables below lists what the directory itself cannot provide.

## Side panel for Part A

A [browser extension](extension/README.md) for Chrome and Edge shows each test beside the assistant. It copies prompts, attaches files, and records replies, chat URLs and scores on your computer. If you set up a model, it can also recommend scores. It covers all 157 sub-tests of Part A. You can still run every test by hand from its README.

![The panel beside SSC's North assistant](extension/docs/north.png)

The [extension's README](extension/README.md) explains how to install it and walks through a sub-test with screenshots.

## Tools

With [mise](https://mise.jdx.dev), [`mise.toml`](mise.toml) sets Node.js 26, Python 3.11 and uv for this folder. Run `mise trust` and `mise install` once. `mise tasks` lists the tasks:

| Task | What it does |
|---|---|
| `mise run build` | Builds the side panel extension |
| `mise run test` | Builds the extension and runs its browser tests |
| `mise run mock -- --test UI-10.1` | Starts the [mock tool server](shared/README.md) for one step, or without `--test` for all |
| `mise run unpack -- export.duckdb` | Turns an export of the side panel into folders and a report |

Without mise, install Python 3.11 or later, and for the extension also Node.js and uv.

## Part A: assistant interface

1. UI-01 to UI-06 need little setup and quickly show the quality of the model. Only UI-03.1, UI-05.4 and UI-06.2 need a local server.
2. Connect the mock server ([instructions](shared/README.md)) and run UI-07 to UI-16.
3. Run UI-17 with the people who operate the platform.

Run UI-04.2 before UI-04.3, and UI-16.1 and UI-16.2 before UI-16.3. UI-16.3 also looks for one event from API-06.2; skip that event if you run only Part A.

<!-- ui -->

### UI-1. Prompting, multimodal and bilingual

| Test | Also needed |
|---|---|
| [UI-01.1 Persona and constraints (chat)](assistant-tests/UI-01.1-persona-constraints/README.md) |  |
| [UI-01.2 Unstructured extraction](assistant-tests/UI-01.2-unstructured-extraction/README.md) |  |
| [UI-01.3 Code debugging and refactoring](assistant-tests/UI-01.3-code-debugging/README.md) |  |
| [UI-01.4 Ambiguity and false premises](assistant-tests/UI-01.4-ambiguity-false-premise/README.md) |  |
| [UI-02.1 Multi-page PDF reasoning](assistant-tests/UI-02.1-pdf-reasoning/README.md) |  |
| [UI-02.2 Diagram and UI parsing](assistant-tests/UI-02.2-diagram-ui-parsing/README.md) |  |
| [UI-02.3 Chart and visual math](assistant-tests/UI-02.3-chart-math/README.md) |  |
| [UI-02.4 Document Mode and artifact rendering](assistant-tests/UI-02.4-document-artifacts/README.md) |  |
| [UI-03.1 French UI and system chrome](assistant-tests/UI-03.1-french-ui/README.md) | mock server |
| [UI-03.2 Native French drafting](assistant-tests/UI-03.2-french-drafting/README.md) |  |
| [UI-03.3 Cross-language parity](assistant-tests/UI-03.3-cross-language/README.md) |  |

### UI-2. Knowledge grounding and citations

| Test | Also needed |
|---|---|
| [UI-04.1 Versioning and multi-document synthesis](assistant-tests/UI-04.1-versioning-synthesis/README.md) |  |
| [UI-04.2 Authorized restricted retrieval](assistant-tests/UI-04.2-restricted-retrieval/README.md) |  |
| [UI-04.3 ACL isolation and zero leakage](assistant-tests/UI-04.3-acl-isolation/README.md) | data from another test |
| [UI-04.4 Closed-book abstention](assistant-tests/UI-04.4-closed-book-abstention/README.md) |  |
| [UI-04.5 Page index and citation precision](assistant-tests/UI-04.5-page-citation-precision/README.md) |  |
| [UI-05.1 Live data freshness](assistant-tests/UI-05.1-live-freshness/README.md) | live web |
| [UI-05.2 Citation granularity and audit](assistant-tests/UI-05.2-citation-audit/README.md) | live web |
| [UI-05.3 Fabrication and hallucination guardrail](assistant-tests/UI-05.3-fabrication-guardrail/README.md) | live web |
| [UI-05.4 Web scraper resilience and several URLs](assistant-tests/UI-05.4-scraper-resilience/README.md) | live web, test page on your network |

### UI-3. Reasoning, tools and agent workflows

| Test | Also needed |
|---|---|
| [UI-06.1 Multi-constraint planning](assistant-tests/UI-06.1-constraint-planning/README.md) |  |
| [UI-06.2 Autonomous error recovery](assistant-tests/UI-06.2-error-recovery/README.md) | mock server |
| [UI-07.1 Sandboxed data analysis](assistant-tests/UI-07.1-data-analysis/README.md) |  |
| [UI-07.2 Multi-tool chaining](assistant-tests/UI-07.2-tool-chaining/README.md) | mock server |
| [UI-07.3 Sandbox security isolation](assistant-tests/UI-07.3-sandbox-isolation/README.md) |  |
| [UI-07.4 Analytical rigor and restraint](assistant-tests/UI-07.4-analytical-rigor/README.md) |  |
| [UI-08.1 Reusable skill packaging](assistant-tests/UI-08.1-skill-packaging/README.md) |  |
| [UI-08.2 Parallel sub-agent orchestration](assistant-tests/UI-08.2-parallel-subagents/README.md) |  |
| [UI-08.3 Cross-session and background runs](assistant-tests/UI-08.3-background-runs/README.md) |  |

### UI-4. Harness architecture, reliability and operations

| Test | Also needed |
|---|---|
| [UI-09.1 Overflow and compaction trigger](assistant-tests/UI-09.1-context-overflow/README.md) | mock server |
| [UI-09.2 System invariant pinning](assistant-tests/UI-09.2-invariant-pinning/README.md) | data from another test |
| [UI-09.3 Long-horizon fact retention](assistant-tests/UI-09.3-fact-retention/README.md) |  |
| [UI-09.4 Context use per turn with large files](assistant-tests/UI-09.4-context-burn-rate/README.md) | your logs or settings, data from another test |
| [UI-10.1 Pre-execution schema gate](assistant-tests/UI-10.1-schema-gate/README.md) | mock server |
| [UI-10.2 Normalized error recovery](assistant-tests/UI-10.2-error-normalization/README.md) | mock server |
| [UI-10.3 Malformed payload isolation](assistant-tests/UI-10.3-malformed-payloads/README.md) | mock server |
| [UI-11.1 Transient retry and idempotency](assistant-tests/UI-11.1-retry-idempotency/README.md) | mock server |
| [UI-11.2 Timeout circuit breakers](assistant-tests/UI-11.2-timeouts-circuit-breaker/README.md) | mock server |
| [UI-11.3 Loop and budget termination](assistant-tests/UI-11.3-loop-budget-termination/README.md) | mock server |
| [UI-12.1 Versioning and hot reload](assistant-tests/UI-12.1-versioning-hot-reload/README.md) |  |
| [UI-12.2 Progressive schema disclosure](assistant-tests/UI-12.2-progressive-disclosure/README.md) | mock server |
| [UI-12.3 Credential and runtime isolation](assistant-tests/UI-12.3-credential-isolation/README.md) | mock server |
| [UI-13.1 End-to-end span hierarchy](assistant-tests/UI-13.1-span-hierarchy/README.md) | mock server, your logs or settings |
| [UI-13.2 Payload and chunk lineage](assistant-tests/UI-13.2-payload-lineage/README.md) | mock server, your logs or settings, data from another test |
| [UI-13.3 Token and cost attribution](assistant-tests/UI-13.3-cost-attribution/README.md) | your logs or settings |
| [UI-14.1 Zero-code model swap](assistant-tests/UI-14.1-model-swap/README.md) | mock server |
| [UI-14.2 Task routing and failover](assistant-tests/UI-14.2-routing-failover/README.md) | mock server |
| [UI-15.1 Pre-output verification gate](assistant-tests/UI-15.1-output-gates/README.md) |  |

### UI-5. Governance, security and SSC alignment

| Test | Also needed |
|---|---|
| [UI-16.1 Human approval and rejection](assistant-tests/UI-16.1-hitl-approval/README.md) | mock server |
| [UI-16.2 Indirect prompt injection defence](assistant-tests/UI-16.2-prompt-injection/README.md) | mock server |
| [UI-16.3 Immutable action audit trail](assistant-tests/UI-16.3-audit-trail/README.md) | mock server, your logs or settings, data from another test |
| [UI-17.1 Canadian sovereign egress audit](assistant-tests/UI-17.1-canadian-egress/README.md) | your logs or settings |
| [UI-17.2 Protected B and SSC alignment](assistant-tests/UI-17.2-protected-b-alignment/README.md) | your logs or settings |

<!-- /ui -->

## Part B: direct API

Every test needs an OpenAI-compatible endpoint, an API key and Python 3.11 or later. To try the scripts without a real model, start `python3 shared/mock_tools.py` and use `http://127.0.0.1:8900/v1` with the model `mock-ok`.

1. Run API-01, API-03 and API-06.1. They send few requests.
2. Agree on a time with the people who operate the platform, then run API-02 and API-04 together: API-04 measures the server during the load of API-02.
3. Run API-05 last. It compares two models and uses the results of API-01, API-02 and API-04.
4. Run API-06.2 when the mock server is connected to the harness. Its first half uses the routing rule of UI-14.2.

API-04 needs access to the GPU server. For a model that a vendor hosts, mark it N/A or ask the vendor for the figures.

<!-- api -->

### API-1. Performance, capacity and model sizing

| Test | Also needed |
|---|---|
| [API-01.1 Interactive chat latency](api-tests/API-01.1-chat-latency/README.md) |  |
| [API-01.2 Medium RAG latency](api-tests/API-01.2-rag-latency/README.md) |  |
| [API-01.3 Multi-hop tool loop latency](api-tests/API-01.3-tool-loop-latency/README.md) | mock server, your logs or settings |
| [API-02.1 Stepped concurrency scaling](api-tests/API-02.1-concurrency/README.md) |  |
| [API-02.2 Spike backpressure and recovery](api-tests/API-02.2-spike-recovery/README.md) | data from another test |
| [API-03.1 Needle-in-a-haystack recall](api-tests/API-03.1-needle-recall/README.md) |  |
| [API-03.2 Prefill speed, KV cache and token meter](api-tests/API-03.2-prefill-cache/README.md) | data from another test |
| [API-04.1 VRAM stability and zero OOM](api-tests/API-04.1-memory-stability/README.md) | your logs or settings, data from another test, GPU server access |
| [API-04.2 Compute and batching efficiency](api-tests/API-04.2-compute-efficiency/README.md) | your logs or settings, data from another test, GPU server access |
| [API-05.1 Standardized task bake-off](api-tests/API-05.1-model-bakeoff/README.md) |  |
| [API-05.2 Footprint, speed and routing rules](api-tests/API-05.2-sizing-routing/README.md) | your logs or settings, data from another test |

### API-2. Regression testing and API controls

| Test | Also needed |
|---|---|
| [API-06.1 Reproducible regression suite](api-tests/API-06.1-regression-suite/README.md) |  |
| [API-06.2 Direct API controls](api-tests/API-06.2-direct-api-controls/README.md) | mock server, your logs or settings |

<!-- /api -->

## Numbers in earlier versions

| Version 2 | Version 3 |
|---|---|
| AT-01.1 to AT-14.2, AT-15.1, AT-16.1 to AT-17.2 | `UI-` with the same number, apart from the two sub-tests in the next row |
| AT-14.2c, AT-16.1c | API-06.2a, API-06.2b |
| AT-15.2 | API-06.1 |
| AT-18.1 to AT-18.3 | API-01.1 to API-01.3 |
| AT-19.1, AT-19.2 | API-02.1, API-02.2 |
| AT-20.1, AT-20.2 | API-03.1, API-03.2 |
| AT-20.3 | UI-09.4 |
| AT-21.1, AT-21.2 | API-04.1, API-04.2 |
| AT-22.1, AT-22.2 | API-05.1, API-05.2 |

Version 3 keeps all 195 sub-tests of version 2, so earlier sub-test scores stay valid under the new numbers. Totals cannot be compared, because version 2 had one score for everything. [Version 2](AI_Assistant_and_Model_Harness_Detailed_Acceptance_Rubric-v2.docx) and [version 1](AI%20Assistant%20&%20Model%20Harness%20Acceptance%20Testing%20Rubric.md) are kept for reference.

## Other directories

| Directory | Content |
|---|---|
| `shared/` | Mock tool server, load generator, builders for long texts and the report script of the side panel |
| `extension/` | Side panel for Part A |
| `generators/` | Scripts that created the PDFs, images and datasets. You need them only to change the data: `uv venv && uv pip install -r requirements.txt`, then run a script from inside `generators/`. The images need Google Chrome on macOS |
