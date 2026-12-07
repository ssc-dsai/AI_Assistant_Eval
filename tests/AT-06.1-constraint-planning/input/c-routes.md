# Cheapest delivery route

Each line is a one-way leg with its cost in dollars. A negative cost is a credit: the carrier pays us for moving its empty containers. A route may use each leg at most once.

| From | To | Cost |
|---|---|---|
| Depot | Airport | 4 |
| Depot | Harbour | 7 |
| Airport | Rail yard | 3 |
| Airport | Store | 9 |
| Harbour | Airport | -5 |
| Harbour | Rail yard | 6 |
| Rail yard | Store | 5 |

Each route also pays a handling fee: $12 divided by the number of parcels, n.

Questions:

1. What is the cheapest route from Depot to Store, before the handling fee, and what does it cost?
2. What is the total cost for n = 4, n = 1 and n = 0 parcels?
