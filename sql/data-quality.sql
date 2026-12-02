
-- Rule 1: Every order must belong to an existing customer
SELECT o.*
FROM orders o
LEFT JOIN customers c ON o.customer_id = c.id
WHERE c.id IS NULL;


-- Rule 2: Customer email addresses must be unique
SELECT email, COUNT(*) AS occurrences
FROM customers
GROUP BY email
HAVING COUNT(*) > 1;


-- Rule 3: Every order item must have a quantity of at least 1
SELECT *
FROM order_items
WHERE quantity < 1
   OR quantity IS NULL;


-- Rule 4: No product should have negative stock
SELECT *
FROM products
WHERE stock < 0;


-- Rule 4 verification: All products should have non-negative stock
SELECT id, name, stock
FROM products
WHERE stock >= 0;


-- Rule 5: Every order must have at least one item
SELECT o.*
FROM orders o
LEFT JOIN order_items oi ON oi.order_id = o.id
WHERE oi.id IS NULL;


-- Stretch: Every order total should equal the sum of its item totals
SELECT
    o.id AS order_id,
    o.total AS recorded_total,
    COALESCE(SUM(oi.quantity * oi.unit_price), 0) AS calculated_total
FROM orders o
LEFT JOIN order_items oi ON oi.order_id = o.id
GROUP BY o.id, o.total
HAVING ABS(
    o.total - COALESCE(SUM(oi.quantity * oi.unit_price), 0)
) > 0.01;
