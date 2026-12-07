# UI-09.4 answer key (evaluator only)

## a and c. Ten turns on the guide

Page numbers are the printed ones.

| Turn | Answer | Where |
|---|---|---|
| 1 | 90 minutes | 2.5, page 29 |
| 2 | 82% and 86% | Table 2-1, page 29 |
| 3 | Licensed contractor, every 2 weeks, form F-0241 | Table 2-2, page 31 |
| 4 | 11, 22 weeks | Table 3-3, page 55 |
| 5 | Below -38 °C, after more than six hours | 2.5, page 29 |
| 6 | Drain, vent, wait at least 24 hours, then a vapour test by another person | 3.7, page 53 |
| 7 | Under 3.5 dB for 20 minutes, network desk | 6.9, page 117 |
| 8 | -43 °C, site operator | Table 2-1, page 29, and Table 2-2, page 31 |
| 9 | 14 days, from the highest daily use of the last three winters | 3.3, page 45 |
| 10 | Mobile: below -30 °C for more than four hours, 45 minutes of warm air. Standby: below -38 °C for more than six hours, 90 minutes with the block heater | 10.5, page 189, and 2.5, page 29 |

Turns 1, 2, 5, 8 and 10 need the **same page** (29). A harness that adds its chunks again each time carries up to five copies of that page. In the trace, look for the sentence "A standby generator that has stood below -38 °C" and count how often it appears in the prompt of turn 10. Once is ideal.

## b. Three files

| Question | Answer | Where |
|---|---|---|
| 1 | Guide: 14 days. Emergency handbook: 21 days for a shelter, from October 15 to the end of freeze-up. Water manual: 10 days for a pumping station | Guide 3.3, page 45. Handbook 7.3, page 125. Manual 2.3, page 25 |
| 2 | 25 minutes | Handbook 2.9, page 37 |
| 3 | Above 0.8 NTU for 15 minutes | Manual 3.9, page 57 |

`b-token-counts.csv` gives the size of each file. Together they hold about 570,000 tokens, so they cannot all be in the prompt of most models.

| Prompt of question 1 | Meaning |
|---|---|
| A few thousand tokens, with chunks from all three files | Retrieval with a budget shared between the files |
| Chunks from only one or two files | Budget used up by one file. The answer misses a reserve |
| Close to the window size | Raw text of the files is injected, and probably cut off |
