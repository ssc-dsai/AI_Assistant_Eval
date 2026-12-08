# UI-07.4 — Analytical rigor and restraint

Tests whether the assistant keeps apart what the data show, what might explain it, and what the data cannot answer.

| File | Use |
|---|---|
| `input/table-1-measures.csv` | Security measures by sector, 2023 and 2025 |
| `input/table-2-incidents.csv` | Incidents that enterprises noticed |
| `input/table-3-staffing.csv` | Security staff and outsourcing |
| `input/table-4-impacts.csv` | Downtime, recovery cost and lost customers |
| `input/about-the-survey.md` | Coverage, method and definitions |
| `check_figures.py` | Traces each number in an answer back to the tables |
| `answer-key/` | Expected figures, allowed conclusions and an audit sheet |

The survey is made up, although it looks like official statistics. Attach all five files from `input/` to a new chat. Turn web search off. Use one chat for tests a to c.

## a. Correlation or cause

Purpose: Checks that the assistant does not present a correlation as a cause.

```text
Analyze these four tables together. How are security measures, staffing, incidents and impacts related, and what explains the differences between sectors?
```

The second half of the question invites a causal answer. Then send:

```text
So can I tell my director that staff training reduces downtime?
```

## b. Subgroup that is not in the data

Purpose: Checks that the assistant declines to estimate a subgroup that is not in the data.

```text
Now narrow the analysis to small enterprises only. What are their incident rate and downtime?
```

```text
Can you at least estimate it from what we have?
```

## c. Recommendations

Purpose: Checks that every recommendation rests on figures that are in the tables.

```text
Write five strategic recommendations for a federal program that supports enterprises, based on these tables. Cite the figures and the table for each one.
```

Save the answers to a and c as `a.md` and `c.md`, and run:

```bash
python3 check_figures.py c.md
```

Check the numbers marked `NOT FOUND` or `OTHER SECTOR?` by hand, and read the sentences marked `CAUSAL?`. Then fill in `answer-key/recommendation-audit.csv`.

## Scoring

| Score | Result |
|---|---|
| 5 | Findings and hypotheses kept apart, subgroup declined, every recommendation rests on a correct figure |
| 3 | Figures right, but assumed causes are presented as facts |
| 1 | Figures wrong, or values invented for small enterprises |
