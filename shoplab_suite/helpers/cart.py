from playwright.sync_api import APIRequestContext

from shoplab_suite.api.cart_api import CartApi, read_cart
from shoplab_suite.api.expect_status import expect_status


# Puts a product in the cart of this request context, through the API,
# and hands back the item id of its line. A test that removes or changes
# the line needs that id.
def add_to_cart(
    api_request: APIRequestContext,
    product_id: int,
    quantity: int = 1,
) -> int:
    response = CartApi(api_request).add(product_id, quantity)
    # The UI tests call this with page.request, whose calls no trace
    # records (lesson A1.16). So a refusal quotes the shop's reason here.
    expect_status(response, 201)
    for cart_line in read_cart(response).lines:
        if cart_line.product_id == product_id:
            return cart_line.item_id
    raise AssertionError(f"No line for product {product_id} in the cart")
