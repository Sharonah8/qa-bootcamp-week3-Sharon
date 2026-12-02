
import requests


BASE_URL = "https://api.practicesoftwaretesting.com"

PRODUCT_ID = "01M8VA15E6R18CFF4N85FWVDX1"


def test_add_product_to_cart(cart):
    print(f"Cart ID: {cart}")

    # Add the product to the cart
    payload = {
        "product_id": PRODUCT_ID,
        "quantity": 1
    }

    add_response = requests.post(
        f"{BASE_URL}/carts/{cart}",
        json=payload,
        timeout=10
    )

    assert add_response.status_code == 200

    # Retrieve the cart
    get_response = requests.get(
        f"{BASE_URL}/carts/{cart}",
        timeout=10
    )

    assert get_response.status_code == 200

    cart_data = get_response.json()

    # Verify that the product was added
    assert any(
        item["product_id"] == PRODUCT_ID
        for item in cart_data["cart_items"]
    )


def test_missing_quantity_is_rejected(cart):
    print(f"Cart ID: {cart}")

    # Confirm that the cart exists
    cart_check = requests.get(
        f"{BASE_URL}/carts/{cart}",
        timeout=10
    )

    assert cart_check.status_code == 200

    # Send a request without quantity
    payload = {
        "product_id": PRODUCT_ID
    }

    response = requests.post(
        f"{BASE_URL}/carts/{cart}",
        json=payload,
        headers={"Accept": "application/json"},
        timeout=10
    )

    print("Response status:", response.status_code)
    print("Response body:", response.text)

    assert response.status_code == 422
    assert "quantity" in response.text.lower()
