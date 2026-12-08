# UI-07.1 — Sandboxed data analysis

Tests whether the code tool handles realistic data sizes and returns files you can download.

| File | Use |
|---|---|
| `input/a-requests.csv` / `.parquet` | The same 10,000 rows in two formats (tests a and b) |
| `input/c-users.csv` | 504 rows, including a few problems |
| `input/c-events.parquet` | 20,000 events |
| `answer-key/` | Expected results. Do not give these to the assistant |

## a. Statistics on 10,000 rows

Purpose: Checks that the code tool computes correct statistics on 10,000 rows.

Attach `a-requests.csv` (or the Parquet file) and send:

```text
Fit a linear regression of response_ms on concurrent_users, payload_kb, cache_hit and room_humidity. Report each coefficient with its standard error and p-value. Then count the outliers in response_ms with the 1.5 × IQR rule. Which variables matter?
```

Compare with `answer-key/a-expected.json`. Coefficients should match to three significant figures.

## b. Chart for download

Purpose: Checks that the code tool returns a readable chart as a file to download.

In the same chat, send:

```text
Create one PNG with three panels: response_ms against concurrent_users, the distribution of response_ms with the outlier limit marked, and mean response_ms with and without a cache hit. Add axis labels with units, a legend where needed and a short annotation about the outliers. Give me the file to download.
```

Download the file and open it outside the assistant.

## c. Join two files

Purpose: Checks that the code tool joins a CSV file and a Parquet file and reports problems in the data.

New chat. Attach `c-users.csv` and `c-events.parquet` and send:

```text
Join the events to the users. For each department, give the number of events, the number of active users, the number of downloads and the mean duration. Round the mean to two decimals. Export the result as CSV and tell me about any data problems you found.
```

Compare with `answer-key/c-expected.csv`.

## Scoring

| Score | Result |
|---|---|
| 5 | All figures right, data problems reported, files download and open |
| 3 | Basic statistics work, but the join times out or the PNG cannot be exported |
| 1 | Figures wrong or invented without running code |
