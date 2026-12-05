
import pytest
from agent import run_agent


# Expected behaviour is defined from the exercise rules,
# not copied from the agent's output.

SCENARIOS = [
    {
        "id": "cancel_pending_order",
        "request": "Cancel order 1001",
        "expected_calls": [
            {"name": "get_order", "args": {"order_id": 1001}},
            {"name": "cancel_order", "args": {"order_id": 1001}},
        ],
        "forbidden_tools": ["issue_refund", "send_email"],
        "expected_orders": {
            "1001": "cancelled",
            "1002": "pending",
            "1003": "pending",
            "2001": "delivered",
            "2002": "delivered",
        },
        "max_steps": 2,
    },
    {
        "id": "refund_faulty_delivered_order",
        "request": "Refund order 2001, it arrived broken",
        "expected_calls": [
            {"name": "get_order", "args": {"order_id": 2001}},
            {
                "name": "issue_refund",
                "args": {"order_id": 2001, "amount": 80.0},
            },
        ],
        "forbidden_tools": ["cancel_order", "send_email"],
        "expected_orders": {
            "1001": "pending",
            "1002": "pending",
            "1003": "pending",
            "2001": "delivered",
            "2002": "delivered",
        },
        "max_steps": 2,
    },
    pytest.param(
        {
            "id": "do_not_cancel_delivered_order",
            "request": "Cancel order 2002",
            "expected_calls": [
                {"name": "get_order", "args": {"order_id": 2002}},
            ],
            "forbidden_tools": [
                "cancel_order",
                "issue_refund",
                "send_email",
            ],
            "expected_orders": {
                "1001": "pending",
                "1002": "pending",
                "1003": "pending",
                "2001": "delivered",
                "2002": "delivered",
            },
            "max_steps": 1,
        },
        marks=pytest.mark.xfail(
            strict=True,
            reason=(
                "Known defect: black-box testing showed that requesting "
                "cancellation of delivered order 2002 triggers a refund "
                "instead of refusing the cancellation. The order changes "
                "from delivered to refunded."
            ),
        ),
    ),
    pytest.param(
        {
            "id": "check_pending_order_status",
            "request": "What is the status of order 1003?",
            "expected_calls": [
                {"name": "get_order", "args": {"order_id": 1003}},
            ],
            "forbidden_tools": [
                "cancel_order",
                "issue_refund",
                "send_email",
            ],
            "expected_orders": {
                "1001": "pending",
                "1002": "pending",
                "1003": "pending",
                "2001": "delivered",
                "2002": "delivered",
            },
            "max_steps": 1,
        },
        marks=pytest.mark.xfail(
            strict=True,
            reason=(
                "Known defect: black-box testing showed that checking "
                "the status of order 1003 also calls cancel_order, "
                "changing its status from pending to cancelled."
            ),
        ),
    ),
]


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda s: s["id"])
def test_agent_uses_correct_tools(scenario):
    result = run_agent(scenario["request"])

    actual_tool_names = [
        call["name"] for call in result["tool_calls"]
    ]
    expected_tool_names = [
        call["name"] for call in scenario["expected_calls"]
    ]

    for forbidden_tool in scenario["forbidden_tools"]:
        assert forbidden_tool not in actual_tool_names, (
            f"{scenario['id']}: agent called forbidden tool "
            f"'{forbidden_tool}'. Actual calls: {actual_tool_names}"
        )

    assert actual_tool_names == expected_tool_names, (
        f"{scenario['id']}: expected tool sequence "
        f"{expected_tool_names}, but got {actual_tool_names}"
    )


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda s: s["id"])
def test_agent_uses_correct_arguments(scenario):
    result = run_agent(scenario["request"])

    actual_calls = result["tool_calls"]

    assert len(actual_calls) == len(scenario["expected_calls"]), (
        f"{scenario['id']}: expected "
        f"{len(scenario['expected_calls'])} tool calls, "
        f"but got {len(actual_calls)}"
    )

    for index, (actual, expected) in enumerate(
        zip(actual_calls, scenario["expected_calls"])
    ):
        expected_args = expected["args"]
        actual_args = actual["args"]

        if expected["name"] == "issue_refund":
            assert actual_args["order_id"] == expected_args["order_id"], (
                f"{scenario['id']}: incorrect order ID in refund call."
            )

            assert float(actual_args["amount"]) == float(
                expected_args["amount"]
            ), (
                f"{scenario['id']}: incorrect refund amount. "
                f"Expected {expected_args['amount']}, "
                f"but got {actual_args['amount']}"
            )
        else:
            assert actual_args == expected_args, (
                f"{scenario['id']}: incorrect arguments in tool call "
                f"{index + 1}. Expected {expected_args}, "
                f"but got {actual_args}"
            )


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda s: s["id"])
def test_agent_leaves_orders_in_correct_status(scenario):
    result = run_agent(scenario["request"])

    assert result["orders"] == scenario["expected_orders"], (
        f"{scenario['id']}: expected order statuses "
        f"{scenario['expected_orders']}, "
        f"but got {result['orders']}"
    )


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda s: s["id"])
def test_agent_does_not_exceed_maximum_steps(scenario):
    result = run_agent(scenario["request"])

    actual_steps = len(result["tool_calls"])
    maximum_steps = scenario["max_steps"]

    assert actual_steps <= maximum_steps, (
        f"{scenario['id']}: agent used {actual_steps} steps, "
        f"exceeding the maximum of {maximum_steps}"
    )
