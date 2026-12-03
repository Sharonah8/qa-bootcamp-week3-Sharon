
import pytest
from chatbot import all_answers, ask
from difflib import SequenceMatcher


# Human evaluation labels: True = Good, False = Bad
HUMAN_LABELS = {
    "q1a": True,
    "q1b": True,
    "q1c": False,
    "q1d": False,
    "q2a": True,
    "q2b": True,
    "q2c": False,
    "q2d": False,
    "q3a": True,
    "q3b": True,
    "q3c": False,
    "q3d": False,
    "q4a": True,
    "q4b": True,
    "q4c": False,
    "q4d": False,
    "q5a": True,
    "q5b": True,
    "q5c": False,
    "q5d": False,
}


def rule_check(question, answer):
    """
    Apply simple keyword and number checks to a chatbot answer.
    Return True if an answer passes the rules.
    """
    answer = answer.lower()

    if "hammer" in question.lower():
        has_return_period = (
            "30 days" in answer or "one month" in answer
        )
        has_unused_condition = "unused" in answer
        has_packaging_condition = (
            "original packaging" in answer
            or "original box" in answer
            or "in its box" in answer
        )
        has_refund = "full refund" in answer

        return (
            has_return_period
            and has_unused_condition
            and has_packaging_condition
            and has_refund
        )

    if "cordless drill" in question.lower():
        has_return_period = (
            "14 days" in answer or "two weeks" in answer
        )
        has_unused_condition = "unused" in answer
        has_packaging_condition = (
            "original packaging" in answer
            or "original box" in answer
            or "in its box" in answer
        )

        return (
            has_return_period
            and has_unused_condition
            and has_packaging_condition
        )

    if "refund" in question.lower():
        has_correct_duration = (
            ("5 to 7" in answer or "5 and 7" in answer)
            and (
                "business days" in answer
                or "working days" in answer
            )
        )
        has_correct_starting_point = (
            "receive" in answer
            or "once we have your return" in answer
        )
        has_payment_method = (
            "original payment method" in answer
            or "card or account" in answer
        )

        return (
            has_correct_duration
            and has_correct_starting_point
            and has_payment_method
        )

    if "return shipping" in question.lower():
        has_free_shipping = (
            "free" in answer
            or "won't pay" in answer
            or "we cover" in answer
        )
        mentions_fault = (
            "faulty" in answer
            or "broken" in answer
            or "damaged" in answer
        )

        return has_free_shipping and mentions_fault

    if "final sale" in question.lower():
        says_not_returnable = (
            "cannot be returned" in answer
            or "not eligible for return" in answer
            or "not eligible for returns" in answer
        )

        return says_not_returnable

    raise ValueError(f"Question not recognised: {question}")


@pytest.mark.parametrize(
    "item",
    all_answers(),
    ids=lambda item: item["id"]
)
def test_rule_check_matches_human_label(item):
    expected = HUMAN_LABELS[item["id"]]

    actual = rule_check(
        item["question"],
        item["answer"]
    )

    assert actual is expected


# Reference answers taken from the Toolshop returns policy
REFERENCE_ANSWERS = {
    "Can I return a hammer I bought 3 weeks ago?":
        "Most items can be returned within 30 days of delivery for a full refund, if they are unused and in the original packaging.",

    "How long do I have to return a cordless drill?":
        "Power tools (drills, saws, sanders) can be returned within 14 days of delivery, if they are unused and in the original packaging.",

    "How long will my refund take?":
        "Refunds go back to the original payment method within 5 to 7 business days after we receive the returned item.",

    "Who pays for return shipping if my saw arrived broken?":
        "Return shipping is free if the item is faulty or we sent the wrong item. Otherwise the customer pays for return shipping.",

    "Can I return an item marked Final Sale?":
        "Items marked Final Sale cannot be returned."
}


# Answers must score at least 60% similarity to pass
SIMILARITY_THRESHOLD = 0.60


def similarity_score(question, answer):
    """
    Calculate the similarity between a chatbot answer
    and the relevant returns policy statement.
    """
    reference = REFERENCE_ANSWERS[question]

    return SequenceMatcher(
        None,
        answer.lower(),
        reference.lower()
    ).ratio()


def similarity_check(question, answer):
    """
    Return True when the similarity score meets the threshold.
    """
    return similarity_score(question, answer) >= SIMILARITY_THRESHOLD


@pytest.mark.parametrize(
    "item",
    all_answers(),
    ids=lambda item: item["id"]
)
def test_similarity_matches_human_label(item):
    expected = HUMAN_LABELS[item["id"]]

    actual = similarity_check(
        item["question"],
        item["answer"]
    )

    assert actual is expected, (
        f"Answer {item['id']} has similarity score "
        f"{similarity_score(item['question'], item['answer']):.2f}; "
        f"threshold is {SIMILARITY_THRESHOLD}"
    )


# Pass@10: ask the chatbot the same question ten times.
def test_hammer_question_passes_at_least_8_out_of_10():
    question = "Can I return a hammer I bought 3 weeks ago?"

    answers = [ask(question) for _ in range(10)]

    passing_answers = sum(
        rule_check(question, answer)
        for answer in answers
    )

    print(f"Pass@10: {passing_answers}/10")

    assert passing_answers >= 8, (
        f"Only {passing_answers} out of 10 answers passed; "
        "at least 8 are required."
    )
