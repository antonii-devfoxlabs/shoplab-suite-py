from playwright.sync_api import APIRequestContext, APIResponse

from shoplab_suite.api.shop_model import ShopModel


# One line of the cart, as the cart API sends it: the fields the suite
# reads. A field the shop adds passes; a field missing, or of another
# type, stops the test where the response is read.
class CartLine(ShopModel):
    item_id: int
    product_id: int
    product_name: str
    quantity: int


class Cart(ShopModel):
    lines: list[CartLine]
    item_count: int


# The body of every response of the cart API: the cart, under "cart"
class CartBody(ShopModel):
    cart: Cart


# Reads the cart out of a response of the cart API, and checks its shape
def read_cart(response: APIResponse) -> Cart:
    return CartBody.model_validate_json(response.body()).cart


# The cart API: its paths, and the request each change sends. Each
# method hands back the response; the test checks its status.
class CartApi:
    def __init__(self, request: APIRequestContext) -> None:
        self.request = request

    def read(self) -> APIResponse:
        return self.request.get("/api/v1/cart")

    def add(self, product_id: int, quantity: int = 1) -> APIResponse:
        return self.request.post(
            "/api/v1/cart/items",
            data={"productId": product_id, "quantity": quantity},
        )

    def change_quantity(self, item_id: int, quantity: int) -> APIResponse:
        return self.request.patch(
            f"/api/v1/cart/items/{item_id}",
            data={"quantity": quantity},
        )

    def remove(self, item_id: int) -> APIResponse:
        return self.request.delete(f"/api/v1/cart/items/{item_id}")
