# Key insights from the uploaded dataset

1. **Thakurli has the highest recorded electricity consumption:** 14,364 kWh across 40 bills in the five-month period.
2. **July 2026 was the peak consumption month:** 14,146 kWh. This was a 13.77% increase compared with June 2026.
3. **Consumption fell after July:** total units decreased by 5.57% in August and by 1.76% in September, then increased slightly by 0.63% in October.
4. **Late payment is common in this sample:** 95 of 300 bills (31.7%) were paid after the due date. A further 25 bills (8.3%) have no payment date and are classified as unpaid.
5. **Thakurli has the highest average bill amount:** ₹4,394.18. This is the average bill amount, not a tariff comparison; the area has 40 bills in the cleaned dataset.

**Data-quality caution:** 11 cleaned records have missing or invalid unit values. SQL `SUM` ignores NULL values, so consumption totals are based only on valid unit entries. Missing payment dates are treated as unpaid because the dataset does not provide another payment-status field.
