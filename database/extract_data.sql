-- Valid orders only (excludes Cancelled / Returned)
SELECT * FROM orders WHERE order_status NOT IN ('Cancelled','Returned');

-- RFM per customer (reference date = day after last order)
SELECT customer_id,
       (SELECT MAX(order_date) FROM orders) + 1 - MAX(order_date) AS recency_days,
       COUNT(DISTINCT order_id) AS frequency,
       SUM(total_amount) AS monetary
FROM orders
WHERE order_status NOT IN ('Cancelled','Returned')
GROUP BY customer_id;
