-- Independent MySQL 8 implementation of src/rfm.py and src/segmentation.py.
DELETE FROM mysql_customer_rfm;
INSERT INTO mysql_customer_rfm
  (customer_id,last_purchase_date,recency,frequency,gross_sales,refund_amount,monetary,
   r_score,f_score,m_score,rfm_score,fm_score,segment)
WITH purchases AS (
  SELECT customer_id, DATE(MAX(invoice_date)) AS last_purchase_date,
         COUNT(DISTINCT invoice_no) AS frequency, ROUND(SUM(line_total),2) AS gross_sales
  FROM transactions WHERE transaction_type='PURCHASE' GROUP BY customer_id
), refunds AS (
  SELECT customer_id, ROUND(SUM(line_total),2) AS refund_amount
  FROM transactions WHERE transaction_type='REFUND' GROUP BY customer_id
), base AS (
  SELECT p.customer_id,p.last_purchase_date,
         DATEDIFF((SELECT DATE(MAX(invoice_date)) + INTERVAL 1 DAY FROM transactions
                   WHERE transaction_type='PURCHASE'),p.last_purchase_date) AS recency,
         p.frequency,p.gross_sales,COALESCE(r.refund_amount,0.00) AS refund_amount,
         ROUND(p.gross_sales+COALESCE(r.refund_amount,0.00),2) AS monetary
  FROM purchases p LEFT JOIN refunds r USING (customer_id)
), scored AS (
  SELECT b.*,
    NTILE(5) OVER (ORDER BY recency DESC,customer_id ASC) AS r_score,
    NTILE(5) OVER (ORDER BY frequency ASC,customer_id ASC) AS f_score,
    NTILE(5) OVER (ORDER BY monetary ASC,customer_id ASC) AS m_score
  FROM base b
), fm AS (
  SELECT s.*,FLOOR((f_score+m_score)/2) AS fm_score FROM scored s
)
SELECT customer_id,last_purchase_date,recency,frequency,gross_sales,refund_amount,monetary,
       r_score,f_score,m_score,CONCAT(r_score,f_score,m_score),fm_score,
       CASE
         WHEN r_score>=4 AND fm_score>=4 THEN 'Champions'
         WHEN r_score=1 AND fm_score>=4 THEN 'Cannot Lose Them'
         WHEN r_score>=4 AND frequency=1 THEN 'New Customers'
         WHEN r_score>=3 AND fm_score>=3 THEN 'Loyal Customers'
         WHEN r_score>=3 AND fm_score<=2 THEN 'Potential Loyalists'
         WHEN r_score<=2 AND fm_score>=3 THEN 'At Risk'
         WHEN r_score<=2 AND fm_score=2 THEN 'Hibernating'
         WHEN r_score<=2 AND fm_score<=1 THEN 'Lost Customers'
       END
FROM fm;
