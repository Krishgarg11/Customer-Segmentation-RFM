-- =====================================================================
-- analysis_queries.sql | Run after rfm_analysis.sql (and create_views.sql for Q12)
-- =====================================================================
SET LINESIZE 200 PAGESIZE 100

-- Q1. Dataset overview by transaction type (GROUP BY)
SELECT transaction_type, COUNT(*) AS line_items, COUNT(DISTINCT invoice_no) AS invoices,
       ROUND(SUM(line_total), 2) AS value
FROM   transactions GROUP BY transaction_type ORDER BY transaction_type;

-- Q2. Customer-wise RFM (JOIN)
SELECT c.customer_id, c.country, r.recency, r.frequency, r.monetary,
       r.r_score, r.f_score, r.m_score, r.rfm_score, r.segment
FROM   customer_rfm r JOIN customers c ON c.customer_id = r.customer_id
ORDER  BY r.monetary DESC, r.customer_id;

-- Q3. Segment-wise customers and revenue with contribution % (GROUP BY + scalar subquery)
SELECT segment, COUNT(*) AS customers, ROUND(SUM(monetary), 2) AS revenue,
       ROUND(100 * COUNT(*) / (SELECT COUNT(*) FROM customer_rfm), 2)      AS pct_customers,
       ROUND(100 * SUM(monetary) / (SELECT SUM(monetary) FROM customer_rfm), 2) AS pct_revenue
FROM   customer_rfm GROUP BY segment ORDER BY revenue DESC, segment;

-- Q4. HAVING + subquery: segments earning more than the average segment revenue
SELECT segment, ROUND(SUM(monetary), 2) AS revenue
FROM   customer_rfm
GROUP  BY segment
HAVING SUM(monetary) > (SELECT AVG(seg_rev) FROM (SELECT SUM(monetary) AS seg_rev
                                                   FROM customer_rfm GROUP BY segment))
ORDER  BY revenue DESC;

-- Q5. HAVING + JOIN: countries with at least 10 scored customers
SELECT c.country, COUNT(*) AS customers, ROUND(SUM(r.monetary), 2) AS revenue
FROM   customer_rfm r JOIN customers c ON c.customer_id = r.customer_id
GROUP  BY c.country HAVING COUNT(*) >= 10 ORDER BY revenue DESC;

-- Q6. Subqueries: customers above average monetary value that also have refunds (EXISTS)
SELECT r.customer_id, r.monetary, r.refund_amount, r.segment
FROM   customer_rfm r
WHERE  r.monetary > (SELECT AVG(monetary) FROM customer_rfm)
AND    EXISTS (SELECT 1 FROM transactions t
               WHERE t.customer_id = r.customer_id AND t.transaction_type = 'REFUND')
ORDER  BY r.monetary DESC, r.customer_id;

-- Q7. Top 10 customers (deterministic: monetary DESC, customer_id ASC)
SELECT customer_id, monetary, frequency, recency, segment
FROM   customer_rfm
ORDER  BY monetary DESC, customer_id ASC
FETCH  FIRST 10 ROWS ONLY;

-- Q8. RANK vs DENSE_RANK overall and within segment (differ only when monetary ties exist)
SELECT customer_id, segment, monetary,
       RANK()       OVER (ORDER BY monetary DESC)                       AS overall_rank,
       DENSE_RANK() OVER (ORDER BY monetary DESC)                       AS overall_dense_rank,
       RANK()       OVER (PARTITION BY segment ORDER BY monetary DESC) AS rank_in_segment,
       DENSE_RANK() OVER (PARTITION BY segment ORDER BY monetary DESC) AS dense_rank_in_segment
FROM   customer_rfm
ORDER  BY overall_rank, customer_id
FETCH  FIRST 25 ROWS ONLY;

-- Q9. NTILE(5) recomputation: stored scores must match (expected mismatches = 0)
SELECT COUNT(*) AS score_mismatches
FROM (SELECT r.*,
             NTILE(5) OVER (ORDER BY recency   DESC, customer_id ASC) AS r2,
             NTILE(5) OVER (ORDER BY frequency ASC,  customer_id ASC) AS f2,
             NTILE(5) OVER (ORDER BY monetary  ASC,  customer_id ASC) AS m2
      FROM customer_rfm r)
WHERE r_score <> r2 OR f_score <> f2 OR m_score <> m2;

-- Q10. Monthly net revenue trend (GROUP BY + CASE: purchases vs refunds)
SELECT TRUNC(invoice_date, 'MM') AS month,
       ROUND(SUM(CASE WHEN transaction_type = 'PURCHASE' THEN line_total ELSE 0 END), 2) AS purchases,
       ROUND(SUM(CASE WHEN transaction_type = 'REFUND'   THEN line_total ELSE 0 END), 2) AS refunds,
       ROUND(SUM(line_total), 2) AS net_revenue
FROM   transactions GROUP BY TRUNC(invoice_date, 'MM') ORDER BY month;

-- Q11. Edge groups: single-order customers and customers with refunds
SELECT CASE WHEN frequency = 1 THEN 'Single-order' ELSE 'Repeat' END AS customer_type,
       COUNT(*) AS customers, ROUND(SUM(monetary), 2) AS revenue
FROM   customer_rfm GROUP BY CASE WHEN frequency = 1 THEN 'Single-order' ELSE 'Repeat' END;
SELECT COUNT(*) AS customers_with_refunds, ROUND(SUM(refund_amount), 2) AS total_refunds
FROM   customer_rfm WHERE refund_amount < 0;

-- Q12. Python vs Oracle reconciliation (load dataset/processed/customer_segments.csv first,
--      via sql/load_python_segments.ctl). Expected: all three counts = 0.
SELECT (SELECT COUNT(*) FROM customer_rfm o JOIN stg_py_segments p ON p.customer_id = o.customer_id
        WHERE o.segment <> p.segment OR o.recency <> p.recency OR o.frequency <> p.frequency
           OR ABS(o.monetary - p.monetary) > 0.005 OR o.r_score <> p.r_score
           OR o.f_score <> p.f_score OR o.m_score <> p.m_score OR o.rfm_score <> p.rfm_score)
         AS value_or_segment_mismatches,
       (SELECT COUNT(*) FROM customer_rfm WHERE customer_id NOT IN (SELECT customer_id FROM stg_py_segments))
         AS only_in_oracle,
       (SELECT COUNT(*) FROM stg_py_segments WHERE customer_id NOT IN (SELECT customer_id FROM customer_rfm))
         AS only_in_python
FROM   dual;
