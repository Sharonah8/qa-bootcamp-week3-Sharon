from profile_validator import is_notified
import pytest


@pytest.mark.parametrize(
    "user, expected",
    [
        (
            {
                "id": 1,
                "username": "TestUser1",
                "settings": {"notifications": True}
            },
            True
        ),
        (
            {
                "id": 2,
                "username": "TestUser2"
            },
            False
        ),
        (
            {
                "id": 3,
                "username": "TestUser3",
                "settings": {}
            },
            False
        ),
        (
            {
                "id": 4,
                "username": "TestUser4",
                "settings": None
            },
            False
        )
    ]
)
def test_is_notified(user, expected):
    assert is_notified(user) is expected