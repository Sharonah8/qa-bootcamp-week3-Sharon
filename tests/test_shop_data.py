
import pytest


@pytest.mark.xfail(
    strict=True,
    reason=(
        "Known database defect: read-only data validation found "
        "orders 1, 24 and 48 without an existing customer."
    ),
)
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


@pytest.mark.xfail(
    strict=True,
    reason=(
        "Known database defect: read-only data validation found "
        "duplicate customer email groups for "
        "faraji.bello@example.com and neema.achola@example.com."
    ),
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
