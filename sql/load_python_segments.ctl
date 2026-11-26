-- Loads the Python results for reconciliation. Run from the PROJECT ROOT:
--   sqlldr userid=USER/PASSWORD@//HOST:1521/SERVICE control=sql/load_python_segments.ctl log=sql/load_seg.log bad=sql/load_seg.bad
OPTIONS (SKIP=1, ERRORS=0)
LOAD DATA
CHARACTERSET UTF8
INFILE 'dataset/processed/customer_segments.csv'
TRUNCATE
INTO TABLE stg_py_segments
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(customer_id, segment, recency, frequency, monetary, r_score, f_score, m_score, rfm_score CHAR)
