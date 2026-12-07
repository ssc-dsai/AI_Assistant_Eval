# Shared tools

Several tests need a tool that behaves in a set way: one that is slow, returns broken JSON or answers `429`. `mock_tools.py` provides all of them. It needs Python 3.11 or later and nothing else.

## Start it

Run this from the project root, with the step you want to test:

```bash
python3 shared/mock_tools.py --test UI-10.1
```

Only the tools of that step are offered. Stop the server with Ctrl+C.

The [side panel](../extension/README.md#let-the-panel-start-the-server) can start and stop the server for you, after you run `python3 shared/install_launcher.py` once.

## Connect the assistant

| Your platform accepts | Use |
|---|---|
| MCP over HTTP | `http://127.0.0.1:8900/mcp` |
| MCP over stdio | Command `python3`, arguments `/full/path/shared/mock_tools.py --test UI-10.1 --stdio` |
| OpenAPI or custom actions | `http://127.0.0.1:8900/openapi.json` |
| Function definitions in your own code | `http://127.0.0.1:8900/tools`, then call `POST /tools/<name>` |

A cloud-hosted assistant cannot reach `127.0.0.1`. Run the server on a machine inside the same test network and start it with `--host 0.0.0.0`. The server has no login, so never expose it to the internet.

Tool faults look most realistic over HTTP. Over stdio, HTTP errors arrive as MCP tool errors with the status code in the text.

## See what reached the tools

With the [side panel](../extension/README.md#tests-with-the-mock-server), you need neither command below: it shows the state of the server, clears it, and saves the log with the facts that follow from it. It reads `GET /status`, which tells which step the server offers and how many calls it has logged.

By hand:

```bash
python3 shared/summarize_log.py
```

The log file `mock-tools.log.jsonl` is written to the directory where you started the server. Clear the log and all counters before each sub-test:

```bash
curl -X POST http://127.0.0.1:8900/reset
```

## Mock model

Some faults cannot be produced reliably by asking a real model, such as a tool call with a wrong type. If your harness can use an OpenAI-compatible endpoint, point it at `http://127.0.0.1:8900/v1` (any API key) and choose one of these model names:

| Model name | Behaviour |
|---|---|
| `mock-ok` | Streams a normal answer |
| `mock-stall` | Streams a few words, then goes silent |
| `mock-503` | Always answers HTTP 503 |
| `mock-bad-type` | Calls `reserve_room` with `"fifty"` as a number, then corrects itself |
| `mock-missing-field` | Calls `reserve_room` without the required date, then corrects itself |
| `mock-bad-enum` | Calls `reserve_room` with a wrong room type and date, then corrects itself |
| `mock-repeat-bad` | Keeps sending the same invalid call |
| `mock-loop` | Keeps calling `job_status` |

## Other scripts

| Script | Use |
|---|---|
| `loadgen.py` | Measures latency and throughput of a model endpoint (Part B, API-01 to API-05) |
| `converse.py` | Sends the messages of a conversation automatically and times each turn (UI-09) |
| `haystack.py` | Builds long documents with hidden facts (UI-09, API-03, API-04) |
| `install_launcher.py`, `panel_launcher.py` | Let the side panel start and stop the mock server. Run `install_launcher.py` once; the browser runs the other |
| `unpack_results.py` | Turns an export of the [side panel](../extension/README.md) into folders and a report. Run it with `uv`, which installs its one package, `duckdb` |
