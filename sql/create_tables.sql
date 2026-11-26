-- =====================================================================
-- create_tables.sql  |  Oracle 12c+  |  Run as the schema owner (SQL*Plus / SQL Developer)
-- Star-style schema: dims CUSTOMERS, PRODUCTS; fact TRANSACTIONS; result CUSTOMER_RFM.
-- =====================================================================
SET DEFINE OFF
BEGIN
  FOR t IN (SELECT table_name FROM user_tables
            WHERE table_name IN ('CUSTOMER_RFM','TRANSACTIONS','PRODUCTS','CUSTOMERS',
                                 'RFM_PARAMS','STG_CLEANED_TRANSACTIONS','STG_PY_SEGMENTS')) LOOP
    EXECUTE IMMEDIATE 'DROP TABLE ' || t.table_name || ' CASCADE CONSTRAINTS PURGE';
  END LOOP;
END;
/

-- Staging: raw text/number copy of dataset/processed/cleaned_transactions.csv
CREATE TABLE stg_cleaned_transactions (
  line_id          NUMBER(10),
  invoice_no       VARCHAR2(20),
  stock_code       VARCHAR2(30),
  description      VARCHAR2(400),
  quantity         NUMBER(10),
  invoice_date_txt VARCHAR2(19),          -- 'YYYY-MM-DD HH24:MI:SS'
  unit_price       NUMBER(12,4),
  customer_id      NUMBER(10),
  country          VARCHAR2(60),
  transaction_type VARCHAR2(10),
  line_total       NUMBER(14,2)
);

-- Staging: Python results (dataset/processed/customer_segments.csv) for reconciliation
CREATE TABLE stg_py_segments (
  customer_id NUMBER(10),
  segment     VARCHAR2(20),
  recency     NUMBER(6),
  frequency   NUMBER(6),
  monetary    NUMBER(14,2),
  r_score     NUMBER(1),
  f_score     NUMBER(1),
  m_score     NUMBER(1),
  rfm_score   VARCHAR2(3)
);

CREATE TABLE customers (
  customer_id NUMBER(10)    CONSTRAINT pk_customers PRIMARY KEY,
  country     VARCHAR2(60)  NOT NULL
);

CREATE TABLE products (
  stock_code  VARCHAR2(30)  CONSTRAINT pk_products PRIMARY KEY,
  description VARCHAR2(400)
);

CREATE TABLE transactions (
  line_id          NUMBER(10)    CONSTRAINT pk_transactions PRIMARY KEY,
  invoice_no       VARCHAR2(20)  NOT NULL,
  stock_code       VARCHAR2(30)  NOT NULL,
  customer_id      NUMBER(10)    NOT NULL,
  quantity         NUMBER(10)    NOT NULL,
  invoice_date     DATE          NOT NULL,
  unit_price       NUMBER(12,4)  NOT NULL,
  line_total       NUMBER(14,2)  NOT NULL,
  transaction_type VARCHAR2(10)  NOT NULL,
  CONSTRAINT fk_txn_customer FOREIGN KEY (customer_id) REFERENCES customers (customer_id),
  CONSTRAINT fk_txn_product  FOREIGN KEY (stock_code)  REFERENCES products (stock_code),
  CONSTRAINT chk_txn_type    CHECK (transaction_type IN ('PURCHASE','REFUND')),
  CONSTRAINT chk_txn_price   CHECK (unit_price > 0),
  CONSTRAINT chk_txn_sign    CHECK ((transaction_type = 'PURCHASE' AND quantity > 0)
                                 OR (transaction_type = 'REFUND'   AND quantity < 0))
);
CREATE INDEX idx_txn_customer ON transactions (customer_id);
CREATE INDEX idx_txn_date     ON transactions (invoice_date);

CREATE TABLE rfm_params (
  snapshot_date DATE NOT NULL
);

CREATE TABLE customer_rfm (
  customer_id        NUMBER(10)   CONSTRAINT pk_customer_rfm PRIMARY KEY,
  last_purchase_date DATE         NOT NULL,
  recency            NUMBER(6)    NOT NULL,
  frequency          NUMBER(6)    NOT NULL,
  gross_sales        NUMBER(14,2) NOT NULL,
  refund_amount      NUMBER(14,2) NOT NULL,
  monetary           NUMBER(14,2) NOT NULL,
  r_score            NUMBER(1)    NOT NULL CHECK (r_score BETWEEN 1 AND 5),
  f_score            NUMBER(1)    NOT NULL CHECK (f_score BETWEEN 1 AND 5),
  m_score            NUMBER(1)    NOT NULL CHECK (m_score BETWEEN 1 AND 5),
  rfm_score          VARCHAR2(3)  NOT NULL,
  fm_score           NUMBER(1)    NOT NULL,
  segment            VARCHAR2(20) NOT NULL,
  CONSTRAINT fk_rfm_customer FOREIGN KEY (customer_id) REFERENCES customers (customer_id),
  CONSTRAINT chk_rfm_segment CHECK (segment IN ('Champions','Loyal Customers','Potential Loyalists',
      'New Customers','At Risk','Cannot Lose Them','Hibernating','Lost Customers'))
);
