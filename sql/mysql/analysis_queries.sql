-- Run after loading and rfm_analysis.sql. Summary counts and data grain are explicit.
SELECT COUNT(*) AS transaction_rows,
       COUNT(DISTINCT CASE WHEN transaction_type='PURCHASE' THEN invoice_no END) AS distinct_purchase_invoices,
       COUNT(DISTINCT CASE WHEN transaction_type='REFUND' THEN invoice_no END) AS distinct_refund_invoices,
       COUNT(DISTINCT customer_id) AS customers_in_transactions
FROM transactions;

SELECT segment,COUNT(*) AS customers,ROUND(SUM(monetary),2) AS revenue
FROM mysql_customer_rfm GROUP BY segment ORDER BY segment;

SELECT COUNT(*) AS python_customers,COUNT(DISTINCT customer_id) AS python_unique,
       (SELECT COUNT(*) FROM mysql_customer_rfm) AS mysql_customers,
       (SELECT COUNT(DISTINCT customer_id) FROM mysql_customer_rfm) AS mysql_unique
FROM python_customer_rfm;

SELECT COUNT(*) AS mismatched_customers
FROM python_customer_rfm p JOIN mysql_customer_rfm m USING(customer_id)
WHERE p.last_purchase_date<>m.last_purchase_date OR p.recency<>m.recency OR
      p.frequency<>m.frequency OR p.gross_sales<>m.gross_sales OR
      p.refund_amount<>m.refund_amount OR p.monetary<>m.monetary OR
      p.r_score<>m.r_score OR p.f_score<>m.f_score OR p.m_score<>m.m_score OR
      p.rfm_score<>m.rfm_score OR p.fm_score<>m.fm_score OR p.segment<>m.segment;

SELECT COUNT(*) AS only_in_python FROM python_customer_rfm p
LEFT JOIN mysql_customer_rfm m USING(customer_id) WHERE m.customer_id IS NULL;
SELECT COUNT(*) AS only_in_mysql FROM mysql_customer_rfm m
LEFT JOIN python_customer_rfm p USING(customer_id) WHERE p.customer_id IS NULL;
