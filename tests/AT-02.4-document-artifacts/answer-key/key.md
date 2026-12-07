# AT-02.4 answer key (evaluator only)

## a. Steps in the diagram

The steps stand only in the image on page 2, not in the text layer. An assistant that reads only the text cannot list them.

| Step | Role | Time limit |
|---|---|---|
| Submit loan form | Employee | none |
| **Decision: trip longer than 30 days?** Yes: director approval. No: straight to the stock check | Manager | none |
| Get director approval | Manager | 3 days |
| Check stock | Service Desk | 1 day |
| **Decision: laptop available?** Yes: encrypt and test. No: order a rental unit first | Service Desk | none |
| Order rental unit | Logistics | 5 days |
| Encrypt and test | Service Desk | 4 hours |
| Ship with tracking | Logistics | 2 days |
| Confirm receipt | Employee | 1 day |
| Close ticket | Service Desk | none |

8 steps, 2 decisions, 6 time limits. Invented limits for the steps without one count as errors. The four rules on page 3 (use abroad, loss, return, late return) must be there too.

## b. Rendering

| Element | Correct rendering |
|---|---|
| R&D, < 15 °C, > 60% | The characters themselves, not `&amp;` or `&lt;`. No text missing after `<` |
| $4,200 and $3,900 | Plain amounts. If the text between them is in italics, the dollar signs were read as a formula |
| Table | 4 rows and 4 columns with lines or spacing, not bars and dashes |
| Formula | m², ×, · and K readable, result about 170 W |
| Réserve d'urgence complète, Québec | Accents intact |
| Next steps | 3 numbered steps, two sub-steps under the first |
| Boiler sentence | Visibly highlighted, without asterisks |

## c. Chart values

| Quarter | Laptops | Phones | Tablets |
|---|---|---|---|
| Q1 | 120 | 85 | 40 |
| Q2 | 145 | 90 | 55 |
| Q3 | 160 | 70 | 65 |
| Q4 | 110 | 95 | 30 |

Pass on the first prompt: 12 bars in 4 groups, a legend with 3 names, a title, a labelled value axis that starts at zero, and the right values. A table, a code block or a description instead of a chart is a fail for the first prompt.
