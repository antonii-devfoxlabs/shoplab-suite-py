from playwright.sync_api import APIRequestContext


# Puts a product in the cart of this request context, through the API,
# and hands back the item id of its line. A test that removes or changes
# the line needs that id.
def add_to_cart(
    api_request: APIRequestContext,
    product_id: int,
    quantity: int = 1,
) -> int:
    response = api_request.post(
        "/api/v1/cart/items",
        data={"productId": product_id, "quantity": quantity},
    )
    assert response.status == 201
    body = response.json()
    for cart_line in body["cart"]["lines"]:
        if cart_line["productId"] == product_id:
            item_id: int = cart_line["itemId"]
            return item_id
    raise AssertionError(f"No line for product {product_id} in the cart")
