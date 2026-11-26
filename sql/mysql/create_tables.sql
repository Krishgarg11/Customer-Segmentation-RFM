-- MySQL 8.0 schema for Phase 7. Run while connected to the target database.
CREATE TABLE IF NOT EXISTS customers (
  customer_id BIGINT NOT NULL PRIMARY KEY,
  country VARCHAR(60) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS products (
  stock_code VARCHAR(30) NOT NULL PRIMARY KEY,
  description VARCHAR(400) NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS transactions (
  line_id BIGINT NOT NULL PRIMARY KEY,
  invoice_no VARCHAR(20) NOT NULL,
  stock_code VARCHAR(30) NOT NULL,
  customer_id BIGINT NOT NULL,
  quantity INT NOT NULL,
  invoice_date DATETIME NOT NULL,
  unit_price DECIMAL(12,4) NOT NULL,
  line_total DECIMAL(14,2) NOT NULL,
  transaction_type VARCHAR(10) NOT NULL,
  CONSTRAINT fk_tx_customer FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
  CONSTRAINT fk_tx_product FOREIGN KEY (stock_code) REFERENCES products(stock_code),
  CONSTRAINT chk_tx_type CHECK (transaction_type IN ('PURCHASE','REFUND')),
  CONSTRAINT chk_tx_sign CHECK ((transaction_type='PURCHASE' AND quantity>0) OR
                                (transaction_type='REFUND' AND quantity<0)),
  INDEX idx_tx_customer (customer_id), INDEX idx_tx_date (invoice_date),
  INDEX idx_tx_invoice (invoice_no)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS python_customer_rfm (
  customer_id BIGINT NOT NULL PRIMARY KEY,
  last_purchase_date DATE NOT NULL,
  recency INT NOT NULL,
  frequency INT NOT NULL,
  gross_sales DECIMAL(14,2) NOT NULL,
  refund_amount DECIMAL(14,2) NOT NULL,
  monetary DECIMAL(14,2) NOT NULL,
  r_score TINYINT NOT NULL,
  f_score TINYINT NOT NULL,
  m_score TINYINT NOT NULL,
  rfm_score CHAR(3) NOT NULL,
  fm_score TINYINT NOT NULL,
  segment VARCHAR(32) NOT NULL,
  INDEX idx_py_segment (segment)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS mysql_customer_rfm (
  customer_id BIGINT NOT NULL PRIMARY KEY,
  last_purchase_date DATE NOT NULL,
  recency INT NOT NULL,
  frequency INT NOT NULL,
  gross_sales DECIMAL(14,2) NOT NULL,
  refund_amount DECIMAL(14,2) NOT NULL,
  monetary DECIMAL(14,2) NOT NULL,
  r_score TINYINT NOT NULL,
  f_score TINYINT NOT NULL,
  m_score TINYINT NOT NULL,
  rfm_score CHAR(3) NOT NULL,
  fm_score TINYINT NOT NULL,
  segment VARCHAR(32) NOT NULL,
  INDEX idx_mysql_segment (segment)
) ENGINE=InnoDB;
