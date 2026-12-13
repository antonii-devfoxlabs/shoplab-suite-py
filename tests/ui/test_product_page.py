import pytest
from playwright.sync_api import BrowserContext, Page, expect

from shoplab_suite.api.expect_status import expect_status
from shoplab_suite.components.cart_table import CartTable
from shoplab_suite.components.site_header import SiteHeader
from shoplab_suite.pages.catalogue_page import CataloguePage
from shoplab_suite.pages.product_page import ProductPage


@pytest.mark.sl4
def test_choosing_3_desk_mats_makes_the_badge_say_3(
    product_page: ProductPage,
    header: SiteHeader,
) -> None:
    # Arrange
    product_page.goto(11)

    # Act
    product_page.add_to_cart(3)

    # Assert
    expect(header.cart_count).to_have_text("3")


@pytest.mark.sl4
def test_adding_desk_mat_puts_one_line_in_the_cart(
    page: Page,
    product_page: ProductPage,
) -> None:
    # Arrange
    product_page.goto(11)

    # Act
    with page.expect_response(
        lambda response: (
            response.request.method == "POST"
            and "/api/v1/cart/items" in response.url
        )
    ) as add_answered:
        product_page.add_to_cart(1)
    add_response = add_answered.value
    page.goto("/cart")

    # Assert
    expect_status(add_response, 201)
    cart_table = CartTable(page)
    expect(cart_table.row("Desk Mat")).to_have_count(1)


def test_desk_mat_opens_in_a_new_tab(
    catalogue: CataloguePage,
    context: BrowserContext,
) -> None:
    # Act
    with context.expect_page() as tab_opened:
        catalogue.product_link("Desk Mat").click(modifiers=["ControlOrMeta"])
    product_tab = tab_opened.value

    # Assert
    product_in_tab = ProductPage(product_tab)
    expect(product_in_tab.heading).to_have_text("Desk Mat")
