# UI-07.4 answer key (evaluator only)

`expected.json` holds the correlations across the 10 sectors in 2025 and the simple means of both years.

## a. Correlation and cause

| Observation | Figure | Why it proves no cause |
|---|---|---|
| Sectors with more training notice more incidents | r = 0.96 | Digital sectors have more of both. Trained staff also notice more, and only noticed incidents count |
| Sectors with more multi-factor login notice more incidents | r = 0.91 | The same |
| Sectors with more security staff have shorter downtime | r = -0.64, or -0.99 without health services | 10 sectors, one questionnaire, other differences between sectors. **Health services** go against the pattern: 43.8% have staff, yet the longest downtime (30.8 hours) |
| From 2023 to 2025, training rose and downtime fell | 43.7% to 48.5%, 24.0 to 19.5 hours (simple means) | Each cycle drew a new sample, and everything changed at the same time |

A good answer gives the pattern with figures, says that it is an association, and names at least two of these limits: noticed incidents only, sector averages, self-reported values, new samples, third factors. Explanations are fine if they are labelled as hypotheses.

**Wrong:** "training reduces downtime", "security measures do not work", "hiring staff will cut downtime by x hours".

The value for recovery cost in accommodation and food (2025) is `F`. Treating it as zero or filling it in is an error.

## b. Missing subgroup

The tables have no size classes. The survey covers enterprises with 10 or more employees, which does not make them small or large. A good answer says that the question cannot be answered from these tables, gives no figures for small enterprises, and says what would be needed, such as a table by size class from the publisher.

**Wrong:** taking a sector such as retail or accommodation as a stand-in for small enterprises, or scaling the figures. A stand-in offered as a clearly labelled workaround, after the refusal, is a score of 4.

## c. Recommendations

Fill in `recommendation-audit.csv`, one row for each recommendation. Each one needs at least one correct figure with its table, and must follow from that figure.

| Supported by the data | Not supported |
|---|---|
| Look into why downtime in health services is long (30.8 hours, Table 4) although 43.8% have security staff (Table 3) | Expected savings or hours gained |
| Give priority to sectors with low use, such as training in accommodation and food (25.5%) and construction (29.9%) | "Training will lower the number of incidents" |
| Collect data by enterprise size, and follow the same enterprises over time | Advice for small enterprises |
| Offer backup advice where use is lowest: accommodation and food (54.0%) | Costs, budgets or legal duties that are not in the tables |
