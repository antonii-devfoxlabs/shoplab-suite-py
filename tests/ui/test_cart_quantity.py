import pytest
from playwright.sync_api import Page, expect

from shoplab_suite.api.expect_status import expect_status
from shoplab_suite.components.cart_table import CartTable
from shoplab_suite.helpers.cart import add_to_cart
from shoplab_suite.pages.catalogue_page import CataloguePage

pytestmark = pytest.mark.sl4


def test_changing_desk_mat_to_2_doubles_its_total(
    catalogue: CataloguePage,
    page: Page,
) -> None:
    # Arrange
    catalogue.add_to_cart("Cable Organizer")
    expect(catalogue.header.cart_count).to_have_text("1")
    catalogue.add_to_cart("Desk Mat")
    expect(catalogue.header.cart_count).to_have_text("2")
    catalogue.header.open_cart()
    cart_table = CartTable(page)

    # Act
    with page.expect_response(
        lambda response: (
            response.request.method == "PATCH"
            and "/api/v1/cart/items/" in response.url
        )
    ) as update_answered:
        cart_table.change_quantity("Desk Mat", 2)
    update_response = update_answered.value

    # Assert
    expect_status(update_response, 200)
    desk_mat_total = page.get_by_test_id("cart-line-11-total")
    expect(desk_mat_total).to_have_text("€44.00")


def test_changing_bird_feeder_to_3_triples_its_total(page: Page) -> None:
    # Arrange: one Bird Feeder in the page's cart, added through the API
    add_to_cart(page.request, 23)
    page.goto("/cart")
    cart_table = CartTable(page)

    # Act
    cart_table.change_quantity("Bird Feeder", 3)

    # Assert
    bird_feeder_total = page.get_by_test_id("cart-line-23-total")
    expect(bird_feeder_total).to_have_text("€89.97")
