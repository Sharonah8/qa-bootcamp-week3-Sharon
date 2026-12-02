
def test_every_order_has_a_customer(db):
    query = """
        SELECT o.id
        FROM orders o
        LEFT JOIN customers c ON o.customer_id = c.id
        WHERE c.id IS NULL;
    """

    cursor = db.execute(query)
    violations = cursor.fetchall()

    assert violations == [], (
        f"Found {len(violations)} orders without an existing customer: "
        f"{violations}"
    )


def test_no_customers_share_an_email(db):
    query = """
        SELECT email, COUNT(*) AS duplicate_count
        FROM customers
        GROUP BY email
        HAVING COUNT(*) > 1;
    """

    cursor = db.execute(query)
    violations = cursor.fetchall()

    assert violations == [], (
        f"Found {len(violations)} duplicate email groups: {violations}"
    )
