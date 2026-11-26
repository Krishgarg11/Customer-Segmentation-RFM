-- SQL*Loader control file. Run from the PROJECT ROOT:
--   sqlldr userid=USER/PASSWORD@//HOST:1521/SERVICE control=sql/load_cleaned_transactions.ctl log=sql/load_txn.log bad=sql/load_txn.bad
OPTIONS (SKIP=1, ERRORS=0)
LOAD DATA
CHARACTERSET UTF8
INFILE 'dataset/processed/cleaned_transactions.csv'
TRUNCATE
INTO TABLE stg_cleaned_transactions
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(line_id, invoice_no, stock_code, description, quantity, invoice_date_txt,
 unit_price, customer_id, country, transaction_type, line_total)
