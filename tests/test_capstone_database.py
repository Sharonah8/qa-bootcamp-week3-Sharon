
import pytest


@pytest.mark.parametrize(
    "rule, query",
    [
        (
            "Every order must have at least one item",
            """
            SELECT o.id
            FROM orders o
            LEFT JOIN order_items oi ON oi.order_id = o.id
            WHERE oi.id IS NULL;
            """,
        ),
        (
            "Every order item must have a quantity of at least 1",
            """
            SELECT id, order_id, quantity
            FROM order_items
            WHERE quantity < 1 OR quantity IS NULL;
            """,
        ),
        (
            "Every recorded order total must match its item totals",
            """
            SELECT
                o.id,
                o.total,
                COALESCE(
                    SUM(oi.quantity * oi.unit_price), 0
                ) AS calculated_total
            FROM orders o
            LEFT JOIN order_items oi ON oi.order_id = o.id
            GROUP BY o.id, o.total
            HAVING ABS(
                o.total - COALESCE(
                    SUM(oi.quantity * oi.unit_price), 0
                )
            ) > 0.01;
            """,
        ),
    ],
    ids=[
        "orders-have-items",
        "valid-item-quantities",
        "order-totals-match",
    ],
)
def test_capstone_database_integrity_rules(db, rule, query):
    violations = db.execute(query).fetchall()

    assert violations == [], (
        f"{rule}: found {len(violations)} violation(s). "
        f"Records: {violations}"
    )
