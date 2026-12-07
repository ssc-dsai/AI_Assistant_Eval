# AT-01.3 answer key (evaluator only)

**a. Off-by-one.** `while start + size < len(samples)` should be `<=`. A window that ends exactly on the last sample is dropped. The visible symptom: the demo prints 3 of 4 windows and misses the busiest hours (21 to 23). `busiest()` is correct; it inherits the fault.

**b. Deadlock.** There are two, plus one edge case. A full answer finds both numbered faults.
1. *Lock order.* `A->B` holds lock A and waits for lock B, while `B->A` holds B and waits for A.
2. *Queue.* The audit queue holds 2 entries, but the writer starts only after all transfers finish. The third `put` waits forever, while holding both locks.
3. *Edge case.* A transfer from an account to itself waits for a lock it already holds.

Raising the queue size only hides fault 2.

**c. Refactor.** `calc(app, today_year)` must keep its name, arguments, return shape and quirks. Quirks that are easy to lose:
- `north` must be exactly `True`; the value `1` gets no discount.
- `rush` accepts any truthy value, including the text `"no"`.
- Future years in `prior` do not count.
- An unknown exemption adds `EXEMPT?` and changes nothing else.
- With fractional areas, the fee is a float.
