
import pytest


@pytest.mark.parametrize(
    "rule, query",
    [
        pytest.param(
            "Every order must have at least one item",
            """
            SELECT o.id
            FROM orders o
            LEFT JOIN order_items oi ON oi.order_id = o.id
            WHERE oi.id IS NULL;
            """,
            marks=pytest.mark.xfail(
                strict=True,
                reason=(
                    "Known database defect: read-only data validation "
                    "found orders 11 and 36 without any order items."
                ),
            ),
            id="orders-have-items",
        ),
        pytest.param(
            "Every order item must have a quantity of at least 1",
            """
            SELECT id, order_id, quantity
            FROM order_items
            WHERE quantity < 1 OR quantity IS NULL;
            """,
            marks=pytest.mark.xfail(
                strict=True,
                reason=(
                    "Known database defect: read-only data validation "
                    "found invalid quantities in items 77, 110, 130 "
                    "and 135."
                ),
            ),
            id="valid-item-quantities",
        ),
        pytest.param(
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
            marks=pytest.mark.xfail(
                strict=True,
                reason=(
                    "Known database defect: read-only data validation "
                    "found order 57 with recorded total 477.90 but "
                    "calculated item total 467.90, a difference of 10.00."
                ),
            ),
            id="order-totals-match",
        ),
    ],
)
def test_capstone_database_integrity_rules(db, rule, query):
    violations = db.execute(query).fetchall()

    assert violations == [], (
        f"{rule}: found {len(violations)} violation(s). "
        f"Records: {violations}"
    )
