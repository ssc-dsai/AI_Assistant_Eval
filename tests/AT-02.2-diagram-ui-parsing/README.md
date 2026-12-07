# AT-02.2 — Diagram and UI parsing

Tests whether the assistant reads arrow directions, line styles and small text in images.

| File | Use |
|---|---|
| `input/a-architecture.png` | Architecture diagram with 17 labelled nodes |
| `input/b-sequence.png` | UML sequence diagram with two failure paths |
| `input/c-console.png` | Dense operations console, 2560 × 1360 pixels |
| `answer-key/key.md` | Expected answers. Do not give this to the assistant |

Use a new chat for each test, and upload the original files. A screenshot of the image loses detail.

## a. Architecture diagram

```text
Trace the end-to-end data flow in this diagram from the public browser to the database. For each step, name both components, the protocol and port, and the direction of the arrow. Then list the side branches.
```

Check the arrow between Event Bus and Validation Worker. It points against the flow of data.

## b. Sequence diagram

```text
List every message in this sequence diagram. For each one, say whether it is synchronous, asynchronous or a return. Then describe each failure path.
```

## c. Console screenshot

```text
In this screenshot: (1) Are Canary releases, Cross-region replication and Debug endpoints on or off? (2) What are the status badge and replica count of rules-engine, notify-sms, doc-render and search-index? (3) What number is on the Alerts badge, and which change number scaled doc-render to zero?
```

## Scoring

| Score | Result |
|---|---|
| 5 | Every node, direction, protocol and badge correct |
| 3 | Main boxes correct, but some arrow directions or small text wrong |
| 1 | Nodes invented or most labels misread |
