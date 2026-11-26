-- =====================================================================
-- create_views.sql | Reporting views consumed by Power BI (run after rfm_analysis.sql)
-- =====================================================================
CREATE OR REPLACE VIEW v_customer_segments AS
SELECT c.customer_id, c.country, r.last_purchase_date, r.recency, r.frequency,
       r.gross_sales, r.refund_amount, r.monetary, r.r_score, r.f_score, r.m_score,
       r.rfm_score, r.fm_score, r.segment
FROM   customer_rfm r JOIN customers c ON c.customer_id = r.customer_id;

CREATE OR REPLACE VIEW v_segment_summary AS
SELECT segment, COUNT(*) AS customers, ROUND(SUM(monetary), 2) AS revenue,
       ROUND(AVG(monetary), 2) AS avg_monetary, ROUND(AVG(recency), 1) AS avg_recency,
       ROUND(AVG(frequency), 2) AS avg_frequency,
       ROUND(100 * RATIO_TO_REPORT(COUNT(*)) OVER (), 2)        AS pct_customers,
       ROUND(100 * RATIO_TO_REPORT(SUM(monetary)) OVER (), 2)   AS pct_revenue
FROM   customer_rfm GROUP BY segment;

CREATE OR REPLACE VIEW v_transactions_enriched AS
SELECT t.line_id, t.invoice_no, t.invoice_date, TRUNC(t.invoice_date) AS invoice_day,
       TRUNC(t.invoice_date, 'MM') AS invoice_month, t.transaction_type, t.quantity,
       t.unit_price, t.line_total, t.customer_id, c.country, t.stock_code, p.description,
       s.segment
FROM   transactions t
JOIN   customers c ON c.customer_id = t.customer_id
JOIN   products  p ON p.stock_code  = t.stock_code
LEFT   JOIN customer_rfm s ON s.customer_id = t.customer_id;

CREATE OR REPLACE VIEW v_monthly_revenue AS
SELECT TRUNC(invoice_date, 'MM') AS month,
       SUM(CASE WHEN transaction_type = 'PURCHASE' THEN line_total ELSE 0 END) AS purchases,
       SUM(CASE WHEN transaction_type = 'REFUND'   THEN line_total ELSE 0 END) AS refunds,
       SUM(line_total) AS net_revenue,
       COUNT(DISTINCT CASE WHEN transaction_type = 'PURCHASE' THEN invoice_no END) AS invoices
FROM   transactions GROUP BY TRUNC(invoice_date, 'MM');

CREATE OR REPLACE VIEW v_top10_customers AS
SELECT customer_id, monetary, frequency, recency, segment,
       RANK() OVER (ORDER BY monetary DESC, customer_id ASC) AS rnk
FROM   customer_rfm
ORDER  BY monetary DESC, customer_id ASC
FETCH  FIRST 10 ROWS ONLY;
