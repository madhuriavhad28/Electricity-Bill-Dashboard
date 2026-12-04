# SQL Query Outputs

Results executed against `electricity_bills.db` from `sql_queries.sql`.

## 1. Top 10 consumers by total units used

```sql
-- 1. Top 10 consumers by total units used
SELECT consumer_no, ROUND(SUM(units_kwh), 2) AS total_units_kwh
FROM electricity_bills
GROUP BY consumer_no
ORDER BY total_units_kwh DESC
LIMIT 10;
```

Rows returned: **10**

| consumer_no | total_units_kwh |
| --- | --- |
| CN100155 | 4104.0 |
| CN100122 | 3973.0 |
| CN100107 | 3702.0 |
| CN100157 | 3106.0 |
| CN100132 | 2971.0 |
| CN100120 | 2671.0 |
| CN100127 | 2587.0 |
| CN100150 | 2152.0 |
| CN100111 | 2150.0 |
| CN100137 | 2105.0 |

## 2. Total amount billed in each month

```sql
-- 2. Total amount billed in each month
SELECT bill_month, ROUND(SUM(amount_inr), 2) AS total_amount_inr
FROM electricity_bills
GROUP BY bill_month
ORDER BY bill_month;
```

Rows returned: **5**

| bill_month | total_amount_inr |
| --- | --- |
| 2026-06 | 147543.5 |
| 2026-07 | 153393.0 |
| 2026-08 | 153049.0 |
| 2026-09 | 150188.5 |
| 2026-10 | 153598.5 |

## 3. Average bill per area

```sql
-- 3. Average bill per area
SELECT area, ROUND(AVG(amount_inr), 2) AS average_bill_inr
FROM electricity_bills
GROUP BY area
ORDER BY average_bill_inr DESC;
```

Rows returned: **6**

| area | average_bill_inr |
| --- | --- |
| Thakurli | 4394.18 |
| Dombivli East | 2906.76 |
| Kalyan East | 2759.72 |
| Titwala | 2364.01 |
| Kalyan West | 1828.56 |
| Dombivli West | 1768.23 |

## 4A. Bills paid after the due date

```sql
-- 4A. Bills paid after the due date
SELECT consumer_no, area, bill_month, due_date, paid_date,
       CAST(julianday(paid_date) - julianday(due_date) AS INTEGER) AS days_late,
       amount_inr
FROM electricity_bills
WHERE paid_date IS NOT NULL
  AND date(paid_date) > date(due_date)
ORDER BY days_late DESC;
```

Rows returned: **95**

| consumer_no | area | bill_month | due_date | paid_date | days_late | amount_inr |
| --- | --- | --- | --- | --- | --- | --- |
| CN100100 | Kalyan West | 2026-06 | 2026-06-25 | 2026-07-10 | 15 | 1276.0 |
| CN100113 | Dombivli West | 2026-06 | 2026-06-25 | 2026-07-10 | 15 | 604.5 |
| CN100119 | Kalyan East | 2026-06 | 2026-06-25 | 2026-07-10 | 15 | 1837.0 |
| CN100121 | Titwala | 2026-06 | 2026-06-25 | 2026-07-10 | 15 | 1327.0 |
| CN100139 | Titwala | 2026-06 | 2026-06-25 | 2026-07-10 | 15 | 1123.0 |
| CN100140 | Kalyan West | 2026-06 | 2026-06-25 | 2026-07-10 | 15 | 2338.5 |
| CN100148 | Thakurli | 2026-06 | 2026-06-25 | 2026-07-10 | 15 | 2117.5 |
| CN100155 | Kalyan East | 2026-06 | 2026-06-25 | 2026-07-10 | 15 | 8786.0 |
| CN100108 | Dombivli West | 2026-07 | 2026-07-25 | 2026-08-09 | 15 | 1429.0 |
| CN100109 | Kalyan West | 2026-07 | 2026-07-25 | 2026-08-09 | 15 | 868.0 |
| CN100120 | Titwala | 2026-07 | 2026-07-25 | 2026-08-09 | 15 | 8054.0 |
| CN100129 | Dombivli West | 2026-07 | 2026-07-25 | 2026-08-09 | 15 | 545.0 |
| CN100131 | Titwala | 2026-07 | 2026-07-25 | 2026-08-09 | 15 | 842.5 |
| CN100140 | Kalyan West | 2026-07 | 2026-07-25 | 2026-08-09 | 15 | 2262.0 |
| CN100150 | Kalyan West | 2026-07 | 2026-07-25 | 2026-08-09 | 15 | 5966.0 |
| CN100155 | Kalyan East | 2026-07 | 2026-07-25 | 2026-08-09 | 15 | 8618.0 |
| CN100159 | Thakurli | 2026-07 | 2026-07-25 | 2026-08-09 | 15 | 766.0 |
| CN100100 | Kalyan West | 2026-08 | 2026-08-25 | 2026-09-09 | 15 | 1675.5 |
| CN100104 | Dombivli East | 2026-08 | 2026-08-25 | 2026-09-09 | 15 | 740.5 |
| CN100109 | Kalyan West | 2026-08 | 2026-08-25 | 2026-09-09 | 15 | 834.0 |
| CN100116 | Kalyan West | 2026-08 | 2026-08-25 | 2026-09-09 | 15 | 1097.5 |
| CN100131 | Titwala | 2026-08 | 2026-08-25 | 2026-09-09 | 15 | 817.0 |
| CN100135 | Thakurli | 2026-08 | 2026-08-25 | 2026-09-09 | 15 | 1837.0 |
| CN100136 | Titwala | 2026-08 | 2026-08-25 | 2026-09-09 | 15 | 2304.5 |
| CN100140 | Kalyan West | 2026-08 | 2026-08-25 | 2026-09-09 | 15 | 1973.0 |
| CN100143 | Dombivli East | 2026-08 | 2026-08-25 | 2026-09-09 | 15 | 1157.0 |
| CN100124 | Dombivli West | 2026-09 | 2026-09-25 | 2026-10-10 | 15 | 1284.5 |
| CN100140 | Kalyan West | 2026-09 | 2026-09-25 | 2026-10-10 | 15 | 2457.5 |
| CN100144 | Kalyan West | 2026-09 | 2026-09-25 | 2026-10-10 | 15 | 647.0 |
| CN100147 | Dombivli West | 2026-09 | 2026-09-25 | 2026-10-10 | 15 | 1165.5 |
| CN100159 | Thakurli | 2026-09 | 2026-09-25 | 2026-10-10 | 15 | 842.5 |
| CN100110 | Kalyan East | 2026-10 | 2026-10-25 | 2026-11-09 | 15 | 834.0 |
| CN100112 | Dombivli West | 2026-10 | 2026-10-25 | 2026-11-09 | 15 | 1225.0 |
| CN100113 | Dombivli West | 2026-10 | 2026-10-25 | 2026-11-09 | 15 | 783.0 |
| CN100118 | Dombivli West | 2026-10 | 2026-10-25 | 2026-11-09 | 15 | 5474.0 |
| CN100132 | Thakurli | 2026-10 | 2026-10-25 | 2026-11-09 | 15 | 7286.0 |
| CN100136 | Titwala | 2026-10 | 2026-10-25 | 2026-11-09 | 15 | 2279.0 |
| CN100141 | Dombivli East | 2026-10 | 2026-10-25 | 2026-11-09 | 15 | 1803.0 |
| CN100147 | Dombivli West | 2026-10 | 2026-10-25 | 2026-11-09 | 15 | 1344.0 |
| CN100156 | Kalyan East | 2026-10 | 2026-10-25 | 2026-11-09 | 15 | 1556.5 |
| CN100159 | Thakurli | 2026-10 | 2026-10-25 | 2026-11-09 | 15 | 655.5 |
| CN100126 | Dombivli West | 2026-06 | 2026-06-25 | 2026-07-03 | 8 | 630.0 |
| CN100136 | Titwala | 2026-06 | 2026-06-25 | 2026-07-03 | 8 | 1505.5 |
| CN100137 | Dombivli West | 2026-06 | 2026-06-25 | 2026-07-03 | 8 | 8138.0 |
| CN100102 | Kalyan East | 2026-07 | 2026-07-25 | 2026-08-02 | 8 | 2500.0 |
| CN100123 | Kalyan West | 2026-07 | 2026-07-25 | 2026-08-02 | 8 | 1344.0 |
| CN100124 | Dombivli West | 2026-07 | 2026-07-25 | 2026-08-02 | 8 | 1412.0 |
| CN100128 | Kalyan West | 2026-07 | 2026-07-25 | 2026-08-02 | 8 | 2024.0 |
| CN100130 | Dombivli West | 2026-07 | 2026-07-25 | 2026-08-02 | 8 | 1174.0 |
| CN100133 | Titwala | 2026-07 | 2026-07-25 | 2026-08-02 | 8 | 783.0 |
| CN100122 | Thakurli | 2026-08 | 2026-08-25 | 2026-09-02 | 8 | 10346.0 |
| CN100129 | Dombivli West | 2026-08 | 2026-08-25 | 2026-09-02 | 8 | 800.0 |
| CN100137 | Dombivli West | 2026-08 | 2026-08-25 | 2026-09-02 | 8 | 5546.0 |
| CN100141 | Dombivli East | 2026-08 | 2026-08-25 | 2026-09-02 | 8 | 1437.5 |
| CN100102 | Kalyan East | 2026-09 | 2026-09-25 | 2026-10-03 | 8 | 2160.0 |
| CN100104 | Dombivli East | 2026-09 | 2026-09-25 | 2026-10-03 | 8 | 672.5 |
| CN100107 | Dombivli East | 2026-09 | 2026-09-25 | 2026-10-03 | 8 | 9842.0 |
| CN100102 | Kalyan East | 2026-10 | 2026-10-25 | 2026-11-02 | 8 | 1573.5 |
| CN100106 | Titwala | 2026-10 | 2026-10-25 | 2026-11-02 | 8 | 1777.5 |
| CN100120 | Titwala | 2026-10 | 2026-10-25 | 2026-11-02 | 8 | 8450.0 |
| CN100121 | Titwala | 2026-10 | 2026-10-25 | 2026-11-02 | 8 | 1828.5 |
| CN100126 | Dombivli West | 2026-10 | 2026-10-25 | 2026-11-02 | 8 | 732.0 |
| CN100135 | Thakurli | 2026-10 | 2026-10-25 | 2026-11-02 | 8 | 1463.0 |
| CN100137 | Dombivli West | 2026-10 | 2026-10-25 | 2026-11-02 | 8 | 7514.0 |
| CN100153 | Titwala | 2026-10 | 2026-10-25 | 2026-11-02 | 8 | 1896.5 |
| CN100102 | Kalyan East | 2026-06 | 2026-06-25 | 2026-06-28 | 3 | 2032.5 |
| CN100109 | Kalyan West | 2026-06 | 2026-06-25 | 2026-06-28 | 3 | 749.0 |
| CN100118 | Dombivli West | 2026-06 | 2026-06-25 | 2026-06-28 | 3 | 3626.0 |
| CN100120 | Titwala | 2026-06 | 2026-06-25 | 2026-06-28 | 3 | 9686.0 |
| CN100132 | Thakurli | 2026-06 | 2026-06-25 | 2026-06-28 | 3 | 6146.0 |
| CN100134 | Dombivli West | 2026-06 | 2026-06-25 | 2026-06-28 | 3 | 1335.5 |
| CN100135 | Thakurli | 2026-06 | 2026-06-25 | 2026-06-28 | 3 | 2245.0 |
| CN100138 | Dombivli West | 2026-06 | 2026-06-25 | 2026-06-28 | 3 | 2253.5 |
| CN100157 | Thakurli | 2026-06 | 2026-06-25 | 2026-06-28 | 3 | 10598.0 |
| CN100144 | Kalyan West | 2026-07 | 2026-07-25 | 2026-07-28 | 3 | 587.5 |
| CN100156 | Kalyan East | 2026-07 | 2026-07-25 | 2026-07-28 | 3 | 1463.0 |
| CN100158 | Dombivli West | 2026-07 | 2026-07-25 | 2026-07-28 | 3 | 1633.0 |
| CN100101 | Dombivli East | 2026-08 | 2026-08-25 | 2026-08-28 | 3 | 1454.5 |
| CN100107 | Dombivli East | 2026-08 | 2026-08-25 | 2026-08-28 | 3 | 10886.0 |
| CN100146 | Thakurli | 2026-08 | 2026-08-25 | 2026-08-28 | 3 | 2032.5 |
| CN100152 | Kalyan East | 2026-08 | 2026-08-25 | 2026-08-28 | 3 | 1548.0 |
| CN100157 | Thakurli | 2026-08 | 2026-08-25 | 2026-08-28 | 3 | 7742.0 |
| CN100126 | Dombivli West | 2026-09 | 2026-09-25 | 2026-09-28 | 3 | 528.0 |
| CN100127 | Dombivli East | 2026-09 | 2026-09-25 | 2026-09-28 | 3 | 6854.0 |
| CN100139 | Titwala | 2026-09 | 2026-09-25 | 2026-09-28 | 3 | 1471.5 |
| CN100149 | Thakurli | 2026-09 | 2026-09-25 | 2026-09-28 | 3 | 1403.5 |
| CN100151 | Kalyan West | 2026-09 | 2026-09-25 | 2026-09-28 | 3 | 1862.5 |
| CN100101 | Dombivli East | 2026-10 | 2026-10-25 | 2026-10-28 | 3 | 1165.5 |
| CN100104 | Dombivli East | 2026-10 | 2026-10-25 | 2026-10-28 | 3 | 579.0 |
| CN100114 | Kalyan East | 2026-10 | 2026-10-25 | 2026-10-28 | 3 | 1752.0 |
| CN100123 | Kalyan West | 2026-10 | 2026-10-25 | 2026-10-28 | 3 | 1590.5 |
| CN100128 | Kalyan West | 2026-10 | 2026-10-25 | 2026-10-28 | 3 | 2075.0 |
| CN100146 | Thakurli | 2026-10 | 2026-10-25 | 2026-10-28 | 3 | 2134.5 |
| CN100148 | Thakurli | 2026-10 | 2026-10-25 | 2026-10-28 | 3 | 1650.0 |
| CN100154 | Kalyan West | 2026-10 | 2026-10-25 | 2026-10-28 | 3 | 1123.0 |

## 4B. Bills not paid at all

```sql
-- 4B. Bills not paid at all
SELECT consumer_no, area, bill_month, due_date, amount_inr
FROM electricity_bills
WHERE paid_date IS NULL
ORDER BY due_date, consumer_no;
```

Rows returned: **25**

| consumer_no | area | bill_month | due_date | amount_inr |
| --- | --- | --- | --- | --- |
| CN100101 | Dombivli East | 2026-06 | 2026-06-25 | 1131.5 |
| CN100111 | Kalyan East | 2026-06 | 2026-06-25 | 5090.0 |
| CN100124 | Dombivli West | 2026-06 | 2026-06-25 | 1454.5 |
| CN100133 | Titwala | 2026-06 | 2026-06-25 | 698.0 |
| CN100145 | Dombivli West | 2026-06 | 2026-06-25 | 893.5 |
| CN100154 | Kalyan West | 2026-06 | 2026-06-25 | 1191.0 |
| CN100159 | Thakurli | 2026-06 | 2026-06-25 | 953.0 |
| CN100105 | Dombivli East | 2026-07 | 2026-07-25 | 834.0 |
| CN100117 | Kalyan West | 2026-07 | 2026-07-25 | 2049.5 |
| CN100121 | Titwala | 2026-07 | 2026-07-25 | 2134.5 |
| CN100139 | Titwala | 2026-07 | 2026-07-25 | 1216.5 |
| CN100145 | Dombivli West | 2026-07 | 2026-07-25 | 1089.0 |
| CN100111 | Kalyan East | 2026-08 | 2026-08-25 | 5942.0 |
| CN100123 | Kalyan West | 2026-08 | 2026-08-25 | 1293.0 |
| CN100128 | Kalyan West | 2026-08 | 2026-08-25 | 1862.5 |
| CN100142 | Dombivli West | 2026-08 | 2026-08-25 | 562.0 |
| CN100145 | Dombivli West | 2026-08 | 2026-08-25 | 1072.0 |
| CN100147 | Dombivli West | 2026-08 | 2026-08-25 | 1497.0 |
| CN100158 | Dombivli West | 2026-08 | 2026-08-25 | 1565.0 |
| CN100110 | Kalyan East | 2026-09 | 2026-09-25 | 1012.5 |
| CN100142 | Dombivli West | 2026-09 | 2026-09-25 | 740.5 |
| CN100117 | Kalyan West | 2026-10 | 2026-10-25 | 2134.5 |
| CN100119 | Kalyan East | 2026-10 | 2026-10-25 | 1633.0 |
| CN100130 | Dombivli West | 2026-10 | 2026-10-25 | 1046.5 |
| CN100133 | Titwala | 2026-10 | 2026-10-25 | 1072.0 |

## 5. Month-on-month change in total units

```sql
-- 5. Month-on-month change in total units
WITH monthly AS (
    SELECT bill_month, SUM(units_kwh) AS total_units_kwh
    FROM electricity_bills
    GROUP BY bill_month
)
SELECT bill_month,
       ROUND(total_units_kwh, 2) AS total_units_kwh,
       ROUND(total_units_kwh - LAG(total_units_kwh) OVER (ORDER BY bill_month), 2) AS change_units,
       ROUND(
         100.0 * (total_units_kwh - LAG(total_units_kwh) OVER (ORDER BY bill_month))
         / NULLIF(LAG(total_units_kwh) OVER (ORDER BY bill_month), 0), 2
       ) AS change_percent
FROM monthly
ORDER BY bill_month;
```

Rows returned: **5**

| bill_month | total_units_kwh | change_units | change_percent |
| --- | --- | --- | --- |
| 2026-06 | 12434.0 | NULL | NULL |
| 2026-07 | 14146.0 | 1712.0 | 13.77 |
| 2026-08 | 13358.0 | -788.0 | -5.57 |
| 2026-09 | 13123.0 | -235.0 | -1.76 |
| 2026-10 | 13206.0 | 83.0 | 0.63 |
