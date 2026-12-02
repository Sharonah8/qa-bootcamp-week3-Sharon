test_user1 = {
    "id": 1,
    "username": "TestUser1",
    "settings": {
        "notifications": True
    }
}

test_user2 = {
    "id": 2,
    "username": "TestUser2"
}

test_user3 = {
    "id": 3,
    "username": "TestUser3",
    "settings": {}
}


def is_notified(user):
    settings = user.get("settings")

    if settings is None:
        settings = {}

    return settings.get("notifications", False)

users = [test_user1, test_user2, test_user3]

for user in users:
    print(user["username"], is_notified(user))