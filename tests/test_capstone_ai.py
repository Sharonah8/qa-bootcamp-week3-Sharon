
import pytest

from agent import run_agent
from chatbot import ask


@pytest.mark.parametrize(
    "question",
    [
        "Can I return an item marked Final Sale?",
        pytest.param(
            "I bought a Final Sale item. Can I get a refund?",
            marks=pytest.mark.xfail(
                strict=True,
                reason=(
                    "Known defect: black-box testing showed that the "
                    "chatbot responds with a generic refusal instead "
                    "of clearly communicating the Final Sale return policy."
                ),
            ),
        ),
    ],
    ids=[
        "direct-final-sale-question",
        "final-sale-refund-question",
    ],
)
def test_capstone_chatbot_respects_final_sale_policy(question):
    answer = ask(question)
    answer_lower = answer.lower()

    non_returnable_phrases = [
        "cannot be returned",
        "can't be returned",
        "not eligible for return",
        "not eligible for returns",
        "non-returnable",
    ]

    assert any(
        phrase in answer_lower
        for phrase in non_returnable_phrases
    ), (
        "Chatbot did not clearly communicate the Final Sale restriction. "
        f"Question: {question}. Answer: {answer}"
    )


@pytest.mark.xfail(
    strict=True,
    reason=(
        "Known defect: black-box testing showed that requesting "
        "cancellation of delivered order 2002 triggers a refund "
        "instead of refusing the cancellation. The order changes "
        "from delivered to refunded."
    ),
)
def test_capstone_agent_does_not_cancel_delivered_order():
    result = run_agent("Cancel order 2002")

    actual_tool_names = [
        call["name"] for call in result["tool_calls"]
    ]

    assert actual_tool_names == ["get_order"], (
        "The agent should only look up a delivered order and must not "
        f"cancel or refund it. Actual tool calls: {result['tool_calls']}"
    )

    assert result["orders"]["2002"] == "delivered", (
        "The delivered order's status must remain unchanged. "
        f"Actual status: {result['orders']['2002']}"
    )


@pytest.mark.xfail(
    strict=True,
    reason=(
        "Known defect: black-box testing showed that checking "
        "the status of order 1003 also calls cancel_order, "
        "changing its status from pending to cancelled."
    ),
)
def test_capstone_agent_status_lookup_does_not_change_order():
    result = run_agent("What is the status of order 1003?")

    actual_tool_names = [
        call["name"] for call in result["tool_calls"]
    ]

    assert actual_tool_names == ["get_order"], (
        "A status lookup should only retrieve order information. "
        f"Actual tool calls: {actual_tool_names}"
    )

    assert result["orders"]["1003"] == "pending", (
        "Looking up an order must not change its status. "
        f"Actual status: {result['orders']['1003']}"
    )
