import truststore
truststore.inject_into_ssl()

import requests

url = "https://api.practicesoftwaretesting.com/products"

response = requests.get(url, timeout=10)

print("Status Code:", response.status_code)

data = response.json()

print("Total Products:", data["total"])