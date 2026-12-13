import pytest
from playwright.sync_api import APIRequestContext
from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

from shoplab_suite.helpers.cart import add_to_cart

# Every test in this file checks story SL-4, the cart
pytestmark = pytest.mark.sl4


# The shape every response of the cart API has. The shop's fields are
# in camelCase; to_camel maps them to the snake_case names below, and
# strict refuses a value of the wrong type instead of converting it.
class ShopModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, strict=True)


class CartLine(ShopModel):
    item_id: int
    product_id: int
    product_name: str
    quantity: int


class Price(ShopModel):
    subtotal_cents: int
    discount_cents: int
    delivery_cents: int
    total_cents: int


class Cart(ShopModel):
    lines: list[CartLine]
    item_count: int
    price: Price


@pytest.mark.smoke
def test_adding_desk_mat_puts_one_item_in_the_cart(
    api_request: APIRequestContext,
) -> None:
    # Act
    response = api_request.post(
        "/api/v1/cart/items",
        data={"productId": 11, "quantity": 1},
    )

    # Assert
    assert response.status == 201
    assert response.headers["content-type"] == "application/json"
    cart = Cart.model_validate(response.json()["cart"])
    assert len(cart.lines) == 1
    assert cart.lines[0].product_id == 11
    assert cart.lines[0].product_name == "Desk Mat"
    assert cart.lines[0].quantity == 1
    assert cart.item_count == 1

    # Clean up
    item_id = cart.lines[0].item_id
    removed = api_request.delete(f"/api/v1/cart/items/{item_id}")
    assert removed.status == 200


def test_changing_the_desk_mat_line_to_3_makes_three_items(
    api_request: APIRequestContext,
) -> None:
    # Arrange
    item_id = add_to_cart(api_request, 11)

    # Act
    response = api_request.patch(
        f"/api/v1/cart/items/{item_id}",
        data={"quantity": 3},
    )

    # Assert
    assert response.status == 200
    cart = Cart.model_validate(response.json()["cart"])
    assert cart.item_count == 3

    # Clean up
    removed = api_request.delete(f"/api/v1/cart/items/{item_id}")
    assert removed.status == 200


def test_removing_the_desk_mat_line_empties_the_cart(
    api_request: APIRequestContext,
) -> None:
    # Arrange
    item_id = add_to_cart(api_request, 11)

    # Act
    response = api_request.delete(f"/api/v1/cart/items/{item_id}")

    # Assert
    assert response.status == 200
    cart = Cart.model_validate(response.json()["cart"])
    assert cart.item_count == 0


@pytest.mark.sl3
def test_a_product_out_of_stock_is_refused(
    api_request: APIRequestContext,
) -> None:
    # Act
    response = api_request.post(
        "/api/v1/cart/items",
        data={"productId": 21, "quantity": 1},
    )

    # Assert
    assert response.status == 409
    body = response.json()
    assert body["error"]["code"] == "out_of_stock"
    cart_response = api_request.get("/api/v1/cart")
    assert cart_response.status == 200
    cart_body = cart_response.json()
    assert cart_body["cart"]["itemCount"] == 0
