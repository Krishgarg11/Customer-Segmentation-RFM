-- =====================================================================
-- rfm_analysis.sql  |  Builds CUSTOMER_RFM with logic identical to src/rfm.py + src/segmentation.py
--   Recency   = snapshot_date - TRUNC(last PURCHASE date); snapshot = TRUNC(max purchase date) + 1
--   Frequency = COUNT(DISTINCT invoice_no) over PURCHASE rows (refunds excluded)
--   Monetary  = SUM(line_total) of PURCHASE + REFUND rows (net of refunds)
--   Scores    = NTILE(5); tie-break ALWAYS customer_id ASC (deterministic, matches Python)
--     R: ORDER BY recency DESC, customer_id   (most recent -> 5)
--     F: ORDER BY frequency ASC, customer_id
--     M: ORDER BY monetary ASC,  customer_id
--   FM = FLOOR((F+M)/2);  segment rules evaluated top-down, first match wins.
-- =====================================================================
DELETE FROM customer_rfm;
DELETE FROM rfm_params;

INSERT INTO rfm_params (snapshot_date)
SELECT TRUNC(MAX(invoice_date)) + 1 FROM transactions WHERE transaction_type = 'PURCHASE';

INSERT INTO customer_rfm (customer_id, last_purchase_date, recency, frequency, gross_sales,
                          refund_amount, monetary, r_score, f_score, m_score, rfm_score,
                          fm_score, segment)
WITH purchases AS (
  SELECT customer_id,
         TRUNC(MAX(invoice_date))        AS last_purchase_date,
         COUNT(DISTINCT invoice_no)      AS frequency,
         ROUND(SUM(line_total), 2)       AS gross_sales
  FROM   transactions
  WHERE  transaction_type = 'PURCHASE'
  GROUP  BY customer_id
),
refunds AS (
  SELECT customer_id, ROUND(SUM(line_total), 2) AS refund_amount
  FROM   transactions
  WHERE  transaction_type = 'REFUND'
  GROUP  BY customer_id
),
base AS (
  SELECT p.customer_id, p.last_purchase_date,
         (SELECT snapshot_date FROM rfm_params) - p.last_purchase_date AS recency,
         p.frequency, p.gross_sales,
         NVL(r.refund_amount, 0)                                       AS refund_amount,
         ROUND(p.gross_sales + NVL(r.refund_amount, 0), 2)             AS monetary
  FROM   purchases p
  LEFT   JOIN refunds r ON r.customer_id = p.customer_id
),
scored AS (
  SELECT b.*,
         NTILE(5) OVER (ORDER BY recency   DESC, customer_id ASC) AS r_score,
         NTILE(5) OVER (ORDER BY frequency ASC,  customer_id ASC) AS f_score,
         NTILE(5) OVER (ORDER BY monetary  ASC,  customer_id ASC) AS m_score
  FROM   base b
),
fm AS (
  SELECT s.*, FLOOR((f_score + m_score) / 2) AS fm_score FROM scored s
)
SELECT customer_id, last_purchase_date, recency, frequency, gross_sales, refund_amount,
       monetary, r_score, f_score, m_score,
       r_score || f_score || m_score AS rfm_score,
       fm_score,
       CASE
         WHEN r_score >= 4 AND fm_score >= 4 THEN 'Champions'
         WHEN r_score  = 1 AND fm_score >= 4 THEN 'Cannot Lose Them'
         WHEN r_score >= 4 AND frequency = 1 THEN 'New Customers'
         WHEN r_score >= 3 AND fm_score >= 3 THEN 'Loyal Customers'
         WHEN r_score >= 3 AND fm_score <= 2 THEN 'Potential Loyalists'
         WHEN r_score <= 2 AND fm_score >= 3 THEN 'At Risk'
         WHEN r_score <= 2 AND fm_score  = 2 THEN 'Hibernating'
         WHEN r_score <= 2 AND fm_score <= 1 THEN 'Lost Customers'
       END AS segment
FROM   fm;
COMMIT;

-- Acceptance check 1: exactly one segment per scored customer (both counts must be equal, no NULLs)
SELECT COUNT(*) AS customers_scored, COUNT(DISTINCT customer_id) AS distinct_customers,
       COUNT(segment) AS with_segment, COUNT(DISTINCT segment) AS segments_populated
FROM   customer_rfm;

-- Acceptance check 2: customer count and revenue per segment
SELECT segment, COUNT(*) AS customers, ROUND(SUM(monetary), 2) AS revenue
FROM   customer_rfm
GROUP  BY segment
ORDER  BY revenue DESC, segment;
