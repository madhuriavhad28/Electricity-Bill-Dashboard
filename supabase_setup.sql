-- Run this script once in your Supabase Dashboard -> SQL Editor
-- to create the electricity_bills table and read policy.

CREATE TABLE IF NOT EXISTS public.electricity_bills (
    consumer_no TEXT NOT NULL,
    consumer_type TEXT NOT NULL,
    area TEXT NOT NULL,
    bill_month TEXT NOT NULL,
    units_kwh DOUBLE PRECISION,
    amount_inr DOUBLE PRECISION NOT NULL,
    bill_date DATE,
    due_date DATE,
    paid_date DATE,
    payment_status TEXT NOT NULL,
    days_late INTEGER,
    PRIMARY KEY (consumer_no, bill_month)
);

ALTER TABLE public.electricity_bills ENABLE ROW LEVEL SECURITY;

GRANT USAGE ON SCHEMA public TO anon, authenticated;
GRANT SELECT ON public.electricity_bills TO anon, authenticated;

DROP POLICY IF EXISTS "Allow public read access" ON public.electricity_bills;
CREATE POLICY "Allow public read access"
    ON public.electricity_bills
    FOR SELECT
    TO anon, authenticated
    USING (true);

-- To upload data from data_cleaning.py:
-- Option A (recommended): put SUPABASE_SERVICE_ROLE_KEY in your local .env file.
-- Option B (quick demo using the publishable key): run the 3 statements below.
-- GRANT INSERT, UPDATE ON public.electricity_bills TO anon, authenticated;
-- DROP POLICY IF EXISTS "Allow demo upsert" ON public.electricity_bills;
-- CREATE POLICY "Allow demo upsert"
--     ON public.electricity_bills
--     FOR ALL
--     TO anon, authenticated
--     USING (true)
--     WITH CHECK (true);
