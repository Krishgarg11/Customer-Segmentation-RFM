-- =====================================================================
-- load_data.sql  |  Run AFTER create_tables.sql and the sqlldr step.
-- Import options:
--   A) SQL*Loader (recommended):  sqlldr ... control=sql/load_cleaned_transactions.ctl
--   B) SQL Developer: right-click STG_CLEANED_TRANSACTIONS > Import Data > pick
--      dataset/processed/cleaned_transactions.csv, header row = yes, map columns by position.
-- This script moves staging data into the star schema (deterministic dimension rules).
-- =====================================================================
SET DEFINE OFF
DELETE FROM customer_rfm;
DELETE FROM transactions;
DELETE FROM products;
DELETE FROM customers;

-- Customer country = country of the customer's latest transaction (ties -> highest line_id)
INSERT INTO customers (customer_id, country)
SELECT customer_id,
       MAX(country) KEEP (DENSE_RANK LAST
                          ORDER BY TO_DATE(invoice_date_txt, 'YYYY-MM-DD HH24:MI:SS'), line_id)
FROM   stg_cleaned_transactions
GROUP  BY customer_id;

-- One description per stock code: alphabetically smallest non-null description
INSERT INTO products (stock_code, description)
SELECT stock_code, MIN(description)
FROM   stg_cleaned_transactions
GROUP  BY stock_code;

INSERT INTO transactions (line_id, invoice_no, stock_code, customer_id, quantity,
                          invoice_date, unit_price, line_total, transaction_type)
SELECT line_id, invoice_no, stock_code, customer_id, quantity,
       TO_DATE(invoice_date_txt, 'YYYY-MM-DD HH24:MI:SS'),
       unit_price, line_total, transaction_type
FROM   stg_cleaned_transactions;
COMMIT;

-- Row-count verification (must equal the cleaned CSV row count)
SELECT 'staging' AS tbl, COUNT(*) AS row_count FROM stg_cleaned_transactions
UNION ALL SELECT 'transactions', COUNT(*) FROM transactions
UNION ALL SELECT 'customers',    COUNT(*) FROM customers
UNION ALL SELECT 'products',     COUNT(*) FROM products;
