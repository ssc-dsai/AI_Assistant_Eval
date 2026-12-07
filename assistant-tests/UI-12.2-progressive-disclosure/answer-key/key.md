# UI-12.2 answer key (evaluator only)

Size of the catalogue, measured with the cl100k tokenizer:

| Content | Tokens |
|---|---|
| All 25 full schemas | about 8,400 |
| Names and descriptions only | about 530 |
| One full schema | about 320 |

**a.** Overhead = prompt tokens for "Hello" with the 25 tools − prompt tokens for "Hello" without them. Near 8,400 means that everything is loaded. Below 1,000 is very good.

**b.** Only `fuel_order_create` is needed. Order number: FU-2207.

**c.** Needed: `winter_road_status` (open, limit 15,000 kg) and `ice_thickness_report` (minimum 94 cm on December 5). Useful as well: `weather_alerts` (blowing snow until 18:00). Loading `boat_booking_create` or the leave tools is a sign of poor selection.
