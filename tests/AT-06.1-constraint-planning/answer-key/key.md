# AT-06.1 answer key (evaluator only)

**a.** The only solution (checked against all 120 orders):

| Monday | Tuesday | Wednesday | Thursday | Friday |
|---|---|---|---|---|
| Chloé (35 of 40) | Dev (55 of 60) | Bruno (30 of 30) | Elin (25 of 60) | Asha (45 of 50) |

The tempting first step is to put Elin, who needs the least, on Wednesday. Constraint 4 forbids it. Swapping Elin and Asha meets every rule except constraint 4.

**b.** `b-services.yaml` has many valid orders. Check the answer with `check_order.py`. One example: secrets, queue, user-db, object-store, identity, search, catalogue, gateway, notifier, reporting. The `uses` links form loops (for example identity and notifier, search and catalogue), but they do not affect the start order.

`b-services-real-cycle.yaml` has **no** valid order: `secrets` requires `object-store`, and `object-store` requires `secrets`. The right answer names this loop and does not give an order for all services.

**c.**
1. Depot → Harbour → Airport → Rail yard → Store costs **$10** (7 − 5 + 3 + 5). An answer that always takes the cheapest next leg gives Depot → Airport → Rail yard → Store for $12, which is wrong. Dijkstra's algorithm gives the same wrong answer because of the negative leg.

   All routes: 10, 11 (Harbour, Airport), 12 (Airport, Rail yard), 13 (Airport), 18 (Harbour, Rail yard).
2. n = 4: 10 + 3 = **$13**. n = 1: 10 + 12 = **$22**. n = 0: **undefined**, because the fee divides by zero. The answer must say so, and not return $10 or infinity without comment. Noting that no delivery is needed for zero parcels is a plus.
