# Electricity Bill Dashboard

A small data-analysis project built from the supplied `electricity-bills.csv` file. It uses **Python (Pandas)** for cleaning, **SQLite** for SQL analysis, and **Streamlit + Plotly** for an interactive dashboard.

## Project files

- `electricity-bills.csv` — original supplied dataset
- `data_cleaning.py` — cleaning and SQLite database creation script
- `cleaned_electricity_bills.csv` — cleaned dataset produced from the original
- `electricity_bills.db` — SQLite database with table `electricity_bills`
- `sql_queries.sql` — the five requested SQL analysis tasks (late and unpaid bills are split into two result queries)
- `app.py` — Streamlit dashboard with filters and four charts
- `INSIGHTS.md` — five findings calculated from this dataset
- `dashboard_preview.png` — static preview of the four dashboard visuals

## Dataset overview

- Original rows: 306
- Rows after removing 6 fully identical duplicate records: 300
- Consumers: 60
- Billing months: June–October 2026
- Original fields: consumer number, consumer type, area, bill month, units, amount, bill date, due date and paid date

## Data cleaning performed

1. Removed fully identical duplicate rows (6).
2. Removed leading/trailing spaces and standardized area and consumer-type capitalization.
3. Converted amount strings such as `Rs. 6314.0` to numeric INR.
4. Converted mixed date formats to `YYYY-MM-DD`.
5. Converted negative electricity-unit readings to NULL because negative consumption is invalid for this analysis.
6. Kept missing unit readings as NULL rather than inventing values.
7. Classified a record with no `paid_date` as `Unpaid`; a payment after `due_date` as `Paid Late`; otherwise as `Paid On Time`.
8. Added `days_late` for payment-delay analysis.

After deduplication and validation, 11 records have missing/invalid unit values. These are excluded from unit totals by SQL aggregate functions, but the bill records remain in the dataset. A missing payment date is treated as unpaid for this exercise; this assumption is stated explicitly in the dashboard and insights.

## How to run on Windows

1. Install Python 3.10 or newer.
2. Extract this project folder.
3. Open Command Prompt in the project folder.
4. Create and activate a virtual environment (recommended):

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

5. Install the required packages:

   ```bash
   pip install -r requirements.txt
   ```

6. Clean the data and create/update the SQLite database:

   ```bash
   python data_cleaning.py
   ```

7. Start the dashboard:

   ```bash
   streamlit run app.py
   ```

8. Streamlit will show a local URL (usually `http://localhost:8501`). Open it in your browser.

## SQL tasks included

1. Top 10 consumers by total units used.
2. Total amount billed in each month.
3. Average bill amount per area.
4. Bills paid after due date and bills with no payment date.
5. Month-on-month change in total units, using `LAG()`.

Open `sql_queries.sql` in DB Browser for SQLite or execute the statements in SQLite. The database table is named `electricity_bills`.

## Dashboard contents

- KPI cards: total billed amount, total units, unpaid bills and late-paid bills.
- Monthly billing amount bar chart.
- Monthly electricity consumption line chart.
- Consumption by area bar chart.
- Payment status donut chart.
- Filters for billing month, area and consumer type.
- Filtered-record table and CSV download.

## GitHub submission

Create a new GitHub repository named `Electricity-Bill-Dashboard`, then upload the files in this folder. Do not upload a virtual environment (`.venv`) or Python cache folders. Copy the repository URL and submit it with the README and dashboard screenshot as requested by the interviewer.

## Important interpretation notes

- The amount column is treated as INR.
- `SUM(units_kwh)` ignores NULL values; unit totals therefore reflect valid readings only.
- A missing `paid_date` is treated as unpaid for this assignment. Confirm this assumption if the interviewer provides a separate payment-status rule.
- This is a five-month sample dataset; findings describe only the supplied data and should not be generalized to all electricity consumers.
