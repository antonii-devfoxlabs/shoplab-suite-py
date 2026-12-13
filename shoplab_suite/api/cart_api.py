from playwright.sync_api import APIRequestContext, APIResponse, FilePayload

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

    # Sends a shopping list as the field "list" of a form, as a browser
    # sends a file (the services only, SV-7). A FilePayload is a file the
    # test sends: its name, its type, and its bytes.
    def upload_list(self, shopping_list: FilePayload) -> APIResponse:
        return self.request.post(
            "/api/v1/cart/list",
            multipart={"list": shopping_list},
        )

    # Gives this cart its own value of the quote setting. Only this cart
    # sees it; the shop's copy does not change (the services only, SV-9)
    def set_own_quote_download(self, allowed: bool) -> APIResponse:
        return self.request.put(
            "/api/v1/cart/settings",
            data={"quoteDownload": allowed},
        )

    # The cart as a PDF file: the response's body is the file's bytes
    # (the services only, SV-8)
    def quote(self) -> APIResponse:
        return self.request.get("/api/v1/cart/quote")
