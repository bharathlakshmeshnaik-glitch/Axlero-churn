-- PostgreSQL schema (owner: Abhishek). Matches data/interim/clean_orders.csv
CREATE TABLE IF NOT EXISTS orders (
    order_id        VARCHAR(20) PRIMARY KEY,
    order_date      DATE NOT NULL,
    customer_id     VARCHAR(20) NOT NULL,
    product_id      VARCHAR(20),
    product_name    VARCHAR(100),
    category        VARCHAR(50),
    brand           VARCHAR(50),
    quantity        INT CHECK (quantity > 0),
    unit_price      NUMERIC(10,2),
    discount        NUMERIC(4,2),
    tax             NUMERIC(10,2),
    shipping_cost   NUMERIC(10,2),
    total_amount    NUMERIC(12,2),
    payment_method  VARCHAR(30),
    order_status    VARCHAR(20),
    city            VARCHAR(50),
    state           VARCHAR(10),
    country         VARCHAR(50),
    seller_id       VARCHAR(20)
);
CREATE INDEX IF NOT EXISTS idx_orders_customer ON orders(customer_id);
CREATE INDEX IF NOT EXISTS idx_orders_date ON orders(order_date);
