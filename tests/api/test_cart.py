import pytest
from playwright.sync_api import APIRequestContext

from shoplab_suite.api.api_error import read_error
from shoplab_suite.api.cart_api import CartApi, read_cart
from shoplab_suite.helpers.cart import add_to_cart

# Every test in this file checks story SL-4, the cart
pytestmark = pytest.mark.sl4


@pytest.mark.smoke
def test_adding_desk_mat_puts_one_item_in_the_cart(
    api_request: APIRequestContext,
) -> None:
    # Arrange
    cart_api = CartApi(api_request)

    # Act
    response = cart_api.add(11)

    # Assert
    assert response.status == 201
    assert response.headers["content-type"] == "application/json"
    cart = read_cart(response)
    assert len(cart.lines) == 1
    assert cart.lines[0].product_id == 11
    assert cart.lines[0].product_name == "Desk Mat"
    assert cart.lines[0].quantity == 1
    assert cart.item_count == 1

    # Clean up
    removed = cart_api.remove(cart.lines[0].item_id)
    assert removed.status == 200


def test_changing_the_desk_mat_line_to_3_makes_three_items(
    api_request: APIRequestContext,
) -> None:
    # Arrange
    cart_api = CartApi(api_request)
    item_id = add_to_cart(api_request, 11)

    # Act
    response = cart_api.change_quantity(item_id, 3)

    # Assert
    assert response.status == 200
    assert read_cart(response).item_count == 3

    # Clean up
    removed = cart_api.remove(item_id)
    assert removed.status == 200


def test_removing_the_desk_mat_line_empties_the_cart(
    api_request: APIRequestContext,
) -> None:
    # Arrange
    item_id = add_to_cart(api_request, 11)

    # Act
    response = CartApi(api_request).remove(item_id)

    # Assert
    assert response.status == 200
    assert read_cart(response).item_count == 0


@pytest.mark.sl3
def test_a_product_out_of_stock_is_refused(
    api_request: APIRequestContext,
) -> None:
    # Arrange
    cart_api = CartApi(api_request)

    # Act
    response = cart_api.add(21)

    # Assert
    assert response.status == 409
    assert read_error(response).code == "out_of_stock"
    cart_response = cart_api.read()
    assert cart_response.status == 200
    assert read_cart(cart_response).item_count == 0
