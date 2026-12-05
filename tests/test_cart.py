
import pytest
import requests


BASE_URL = "https://api.practicesoftwaretesting.com"


@pytest.fixture
def available_product_id():
    """
    Dynamically retrieve an in-stock product from the API.
    Avoids relying on hardcoded product IDs that may become stale.
    """
    response = requests.get(
        f"{BASE_URL}/products",
        timeout=10
    )

    assert response.status_code == 200, (
        f"Could not retrieve products. "
        f"Status: {response.status_code}, "
        f"Response: {response.text}"
    )

    products = response.json().get("data", [])

    available_product = next(
        (
            product
            for product in products
            if product.get("in_stock") is True and product.get("id")
        ),
        None
    )

    assert available_product is not None, (
        "No in-stock products with valid IDs were found in the API response."
    )

    product_id = available_product["id"]

    print(
        f"Selected product: {available_product['name']} "
        f"(ID: {product_id})"
    )

    return product_id


def test_add_product_to_cart(cart, available_product_id):
    print(f"Cart ID: {cart}")

    payload = {
        "product_id": available_product_id,
        "quantity": 1
    }

    add_response = requests.post(
        f"{BASE_URL}/carts/{cart}",
        json=payload,
        timeout=10
    )

    print("Add response status:", add_response.status_code)
    print("Add response body:", add_response.text)

    assert add_response.status_code == 200

    get_response = requests.get(
        f"{BASE_URL}/carts/{cart}",
        timeout=10
    )

    assert get_response.status_code == 200

    cart_data = get_response.json()

    assert any(
        item["product_id"] == available_product_id
        for item in cart_data["cart_items"]
    )


def test_missing_quantity_is_rejected(cart, available_product_id):
    print(f"Cart ID: {cart}")

    cart_check = requests.get(
        f"{BASE_URL}/carts/{cart}",
        timeout=10
    )

    assert cart_check.status_code == 200

    payload = {
        "product_id": available_product_id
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
