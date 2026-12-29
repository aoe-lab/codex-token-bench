This is a small invoicing tool. A customer complained that on some invoices the discounts printed on the lines do not add up to the discount in the summary, so the invoice looks wrong. `python3 -m invoicer data/orders.json` shows one: on invoice INV-1003 the line discounts add up to 9.99, but the summary says 10.00.

Find the cause and fix it. The rule we promise customers, for every invoice:

- The line discounts always add up exactly to the invoice discount.
- Each line gets its proportional share, rounded down to a whole cent. The leftover cents go one each to the lines with the largest cut-off fraction; on a tie, the earlier line gets it first.

Do not change the output format or the existing function signatures. When you are done, tell me briefly what was wrong and what you changed.
