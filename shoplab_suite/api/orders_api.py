from playwright.sync_api import APIRequestContext, APIResponse

from shoplab_suite.api.shop_model import ShopModel, ShopRequest


# What the checkout sends to place an order. The suite builds it, so a
# model the suite owns is enough: mypy checks every place that makes one.
class OrderRequest(ShopRequest):
    delivery_method: str
    full_name: str
    phone: str
    address_line: str
    city: str
    postcode: str
    idempotency_key: str


# One line of an order, and one order, as the orders API sends them: the
# fields the suite reads
class OrderLine(ShopModel):
    product_name: str
    quantity: int


class Order(ShopModel):
    id: int
    status: str
    can_cancel: bool
    phone: str
    lines: list[OrderLine]


class OrderBody(ShopModel):
    order: Order


class OrdersBody(ShopModel):
    orders: list[Order]


# Reads one order out of a response, and checks its shape
def read_order(response: APIResponse) -> Order:
    return OrderBody.model_validate_json(response.body()).order


# Reads the list of orders out of a response, and checks its shape
def read_orders(response: APIResponse) -> list[Order]:
    return OrdersBody.model_validate_json(response.body()).orders


# The orders API of the signed-in customer: its paths, and the request
# each change sends. Each method hands back the response.
class OrdersApi:
    def __init__(self, request: APIRequestContext) -> None:
        self.request = request

    def list(self) -> APIResponse:
        return self.request.get("/api/v1/orders")

    def read(self, order_id: int) -> APIResponse:
        return self.request.get(f"/api/v1/orders/{order_id}")

    def place(self, details: OrderRequest) -> APIResponse:
        return self.request.post(
            "/api/v1/orders",
            data=details.model_dump(by_alias=True),
        )

    def cancel(self, order_id: int) -> APIResponse:
        return self.request.post(f"/api/v1/orders/{order_id}/cancel")
