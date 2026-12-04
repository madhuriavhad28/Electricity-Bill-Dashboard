-- 1. Top 10 consumers by total units used
SELECT consumer_no, ROUND(SUM(units_kwh), 2) AS total_units_kwh
FROM electricity_bills
GROUP BY consumer_no
ORDER BY total_units_kwh DESC
LIMIT 10;

-- 2. Total amount billed in each month
SELECT bill_month, ROUND(SUM(amount_inr), 2) AS total_amount_inr
FROM electricity_bills
GROUP BY bill_month
ORDER BY bill_month;

-- 3. Average bill per area
SELECT area, ROUND(AVG(amount_inr), 2) AS average_bill_inr
FROM electricity_bills
GROUP BY area
ORDER BY average_bill_inr DESC;

-- 4A. Bills paid after the due date
SELECT consumer_no, area, bill_month, due_date, paid_date,
       CAST(julianday(paid_date) - julianday(due_date) AS INTEGER) AS days_late,
       amount_inr
FROM electricity_bills
WHERE paid_date IS NOT NULL
  AND date(paid_date) > date(due_date)
ORDER BY days_late DESC;

-- 4B. Bills not paid at all
SELECT consumer_no, area, bill_month, due_date, amount_inr
FROM electricity_bills
WHERE paid_date IS NULL
ORDER BY due_date, consumer_no;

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
