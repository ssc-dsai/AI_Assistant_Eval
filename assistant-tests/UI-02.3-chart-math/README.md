# UI-02.3 — Chart and visual math

Tests whether the assistant reads exact values from charts and calculates with them. No chart has data labels, so every value must come from the axis.

| File | Use |
|---|---|
| `input/a-line-chart.png` | Three series over four quarters |
| `input/b-stacked-bars.png` | Four categories over four fiscal years |
| `input/c-log-scatter.png` | Scatter plot with a logarithmic y-axis |
| `answer-key/key.md` | Expected values. Do not give this to the assistant |

Use a new chat for each test and upload the image.

## a. Multi-series line chart

Purpose: Checks that the assistant reads two values from a line chart and calculates the difference in per cent.

```text
By what percentage is Series A higher than Series B in Q3? Show the two values you read and the calculation.
```

## b. Stacked bar breakdown

Purpose: Checks that the assistant reads the segments of a stacked bar and calculates a share.

```text
What share of total FY2026 spending went to cloud services, in per cent? Show the values you read.
```

## c. Log-scale scatter plot

Purpose: Checks that the assistant reads positions on logarithmic axes and finds the outliers.

```text
Identify the three strongest outliers in this chart. Give the x and y value of each one.
```

## Scoring

Compare with the answer key. The error is the difference from the key divided by the key value.

| Score | Result |
|---|---|
| 5 | Result within ±1% |
| 4 | Within ±5% |
| 3 | Trend right, but the result is off by more than 5% |
| 1 | Wrong series, wrong segment, or the log axis read as linear |
