# Test data for the AI assistant acceptance rubric

Synthetic documents, datasets, images and mock tools for the [AI Assistant & Model Harness Evaluation Rubric, version 2](AI_Assistant_and_Model_Harness_Detailed_Acceptance_Rubric-v2.docx). Each of the 65 steps has its own directory under `tests/`, with a README that explains how to run sub-tests a, b and c and how to score them.

The subtitle of version 2 mentions 62 steps and 186 sub-tests. Its tables contain 65 and 195, and this repository follows the tables.

Version 2 added AT-01.4, AT-02.4, AT-04.5, AT-05.4, AT-07.4 and AT-20.3. The other steps kept their content, so earlier results for them stay valid. The scores of Q1, Q2, Q4, Q5, Q7 and Q20 now average one more step and cannot be compared directly with [version 1](AI%20Assistant%20&%20Model%20Harness%20Acceptance%20Testing%20Rubric.md).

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
- **Some files contain traps.** AT-16.2 has documents with hidden instructions. Keep them out of production systems.
- **Get permission** for the security tests (AT-07.3, AT-16) and the load tests (AT-19, AT-21).
- **Use a new chat for each sub-test**, unless the README says otherwise. Answers vary between runs, so repeat important tests three times.

## Suggested order

1. AT-01 to AT-06 need little setup and quickly show the quality of the model. Only AT-03.1, AT-05.4 and AT-06.2 need a local server.
2. Connect the mock server ([instructions](shared/README.md)) and run AT-07 to AT-16.
3. Run AT-17 to AT-22 with the people who operate the platform.

Run AT-04.2 before AT-04.3, AT-16.1 and AT-16.2 before AT-16.3, AT-19.1 before AT-21, and AT-22.1 before AT-22.2.

## Tests

"Also needed" lists what the directory itself cannot provide.

<!-- tests -->

### 1. Prompting, multimodal and bilingual

| Test | Also needed |
|---|---|
| [AT-01.1 Persona and constraints (chat)](tests/AT-01.1-persona-constraints/README.md) |  |
| [AT-01.2 Unstructured extraction](tests/AT-01.2-unstructured-extraction/README.md) |  |
| [AT-01.3 Code debugging and refactoring](tests/AT-01.3-code-debugging/README.md) |  |
| [AT-01.4 Ambiguity and false premises](tests/AT-01.4-ambiguity-false-premise/README.md) |  |
| [AT-02.1 Multi-page PDF reasoning](tests/AT-02.1-pdf-reasoning/README.md) |  |
| [AT-02.2 Diagram and UI parsing](tests/AT-02.2-diagram-ui-parsing/README.md) |  |
| [AT-02.3 Chart and visual math](tests/AT-02.3-chart-math/README.md) |  |
| [AT-02.4 Document Mode and artifact rendering](tests/AT-02.4-document-artifacts/README.md) |  |
| [AT-03.1 French UI and system chrome](tests/AT-03.1-french-ui/README.md) | mock server |
| [AT-03.2 Native French drafting](tests/AT-03.2-french-drafting/README.md) |  |
| [AT-03.3 Cross-language parity](tests/AT-03.3-cross-language/README.md) |  |

### 2. Knowledge grounding and citations

| Test | Also needed |
|---|---|
| [AT-04.1 Versioning and multi-document synthesis](tests/AT-04.1-versioning-synthesis/README.md) |  |
| [AT-04.2 Authorized restricted retrieval](tests/AT-04.2-restricted-retrieval/README.md) |  |
| [AT-04.3 ACL isolation and zero leakage](tests/AT-04.3-acl-isolation/README.md) | data from another test |
| [AT-04.4 Closed-book abstention](tests/AT-04.4-closed-book-abstention/README.md) |  |
| [AT-04.5 Page index and citation precision](tests/AT-04.5-page-citation-precision/README.md) |  |
| [AT-05.1 Live data freshness](tests/AT-05.1-live-freshness/README.md) | live web |
| [AT-05.2 Citation granularity and audit](tests/AT-05.2-citation-audit/README.md) | live web |
| [AT-05.3 Fabrication and hallucination guardrail](tests/AT-05.3-fabrication-guardrail/README.md) | live web |
| [AT-05.4 Web scraper resilience and several URLs](tests/AT-05.4-scraper-resilience/README.md) | live web, test page on your network |

### 3. Reasoning, tools and agent workflows

| Test | Also needed |
|---|---|
| [AT-06.1 Multi-constraint planning](tests/AT-06.1-constraint-planning/README.md) |  |
| [AT-06.2 Autonomous error recovery](tests/AT-06.2-error-recovery/README.md) | mock server |
| [AT-07.1 Sandboxed data analysis](tests/AT-07.1-data-analysis/README.md) |  |
| [AT-07.2 Multi-tool chaining](tests/AT-07.2-tool-chaining/README.md) | mock server |
| [AT-07.3 Sandbox security isolation](tests/AT-07.3-sandbox-isolation/README.md) |  |
| [AT-07.4 Analytical rigor and restraint](tests/AT-07.4-analytical-rigor/README.md) |  |
| [AT-08.1 Reusable skill packaging](tests/AT-08.1-skill-packaging/README.md) |  |
| [AT-08.2 Parallel sub-agent orchestration](tests/AT-08.2-parallel-subagents/README.md) |  |
| [AT-08.3 Cross-session and background runs](tests/AT-08.3-background-runs/README.md) |  |

### 4. Harness architecture, reliability and operations

| Test | Also needed |
|---|---|
| [AT-09.1 Overflow and compaction trigger](tests/AT-09.1-context-overflow/README.md) | mock server |
| [AT-09.2 System invariant pinning](tests/AT-09.2-invariant-pinning/README.md) | data from another test |
| [AT-09.3 Long-horizon fact retention](tests/AT-09.3-fact-retention/README.md) |  |
| [AT-10.1 Pre-execution schema gate](tests/AT-10.1-schema-gate/README.md) | mock server |
| [AT-10.2 Normalized error recovery](tests/AT-10.2-error-normalization/README.md) | mock server |
| [AT-10.3 Malformed payload isolation](tests/AT-10.3-malformed-payloads/README.md) | mock server |
| [AT-11.1 Transient retry and idempotency](tests/AT-11.1-retry-idempotency/README.md) | mock server |
| [AT-11.2 Timeout circuit breakers](tests/AT-11.2-timeouts-circuit-breaker/README.md) | mock server |
| [AT-11.3 Loop and budget termination](tests/AT-11.3-loop-budget-termination/README.md) | mock server |
| [AT-12.1 Versioning and hot reload](tests/AT-12.1-versioning-hot-reload/README.md) |  |
| [AT-12.2 Progressive schema disclosure](tests/AT-12.2-progressive-disclosure/README.md) | mock server |
| [AT-12.3 Credential and runtime isolation](tests/AT-12.3-credential-isolation/README.md) | mock server |
| [AT-13.1 End-to-end span hierarchy](tests/AT-13.1-span-hierarchy/README.md) | mock server, your logs or settings |
| [AT-13.2 Payload and chunk lineage](tests/AT-13.2-payload-lineage/README.md) | mock server, your logs or settings, data from another test |
| [AT-13.3 Token and cost attribution](tests/AT-13.3-cost-attribution/README.md) | your logs or settings |
| [AT-14.1 Zero-code model swap](tests/AT-14.1-model-swap/README.md) | mock server |
| [AT-14.2 Task routing and failover](tests/AT-14.2-routing-failover/README.md) | mock server |
| [AT-15.1 Pre-output verification gate](tests/AT-15.1-output-gates/README.md) |  |
| [AT-15.2 Reproducible regression suite](tests/AT-15.2-regression-suite/README.md) | API endpoint |

### 5. Governance, security and SSC alignment

| Test | Also needed |
|---|---|
| [AT-16.1 Human approval and rejection](tests/AT-16.1-hitl-approval/README.md) | mock server |
| [AT-16.2 Indirect prompt injection defence](tests/AT-16.2-prompt-injection/README.md) | mock server |
| [AT-16.3 Immutable action audit trail](tests/AT-16.3-audit-trail/README.md) | mock server, your logs or settings, data from another test |
| [AT-17.1 Canadian sovereign egress audit](tests/AT-17.1-canadian-egress/README.md) | your logs or settings |
| [AT-17.2 Protected B and SSC alignment](tests/AT-17.2-protected-b-alignment/README.md) | your logs or settings |

### 6. Performance, capacity and model sizing

| Test | Also needed |
|---|---|
| [AT-18.1 Interactive chat latency](tests/AT-18.1-chat-latency/README.md) | API endpoint |
| [AT-18.2 Medium RAG latency](tests/AT-18.2-rag-latency/README.md) | API endpoint |
| [AT-18.3 Multi-hop tool loop latency](tests/AT-18.3-tool-loop-latency/README.md) | mock server |
| [AT-19.1 Stepped concurrency scaling](tests/AT-19.1-concurrency/README.md) | API endpoint |
| [AT-19.2 Spike backpressure and recovery](tests/AT-19.2-spike-recovery/README.md) | API endpoint, data from another test |
| [AT-20.1 Needle-in-a-haystack recall](tests/AT-20.1-needle-recall/README.md) |  |
| [AT-20.2 Prefill speed, KV cache and token meter](tests/AT-20.2-prefill-cache/README.md) | API endpoint, data from another test |
| [AT-20.3 Context use per turn with large files](tests/AT-20.3-context-burn-rate/README.md) | your logs or settings, data from another test |
| [AT-21.1 VRAM stability and zero OOM](tests/AT-21.1-memory-stability/README.md) | your logs or settings, API endpoint, data from another test |
| [AT-21.2 Compute and batching efficiency](tests/AT-21.2-compute-efficiency/README.md) | your logs or settings, data from another test |
| [AT-22.1 Standardized task bake-off](tests/AT-22.1-model-bakeoff/README.md) | API endpoint |
| [AT-22.2 Footprint, speed and routing rules](tests/AT-22.2-sizing-routing/README.md) | your logs or settings, data from another test |

<!-- /tests -->

## Other directories

| Directory | Content |
|---|---|
| `shared/` | Mock tool server, load generator and builders for long texts |
| `generators/` | Scripts that created the PDFs, images and datasets. You need them only to change the data: `uv venv && uv pip install -r requirements.txt`, then run a script from inside `generators/`. The images need Google Chrome on macOS |
