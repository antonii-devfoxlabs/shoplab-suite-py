import pytest
from playwright.sync_api import Page, expect

from shoplab_suite.api.cart_api import CartApi
from shoplab_suite.api.expect_status import expect_status
from shoplab_suite.components.cart_table import CartTable
from shoplab_suite.helpers.cart import add_to_cart
from shoplab_suite.pages.catalogue_page import CataloguePage


@pytest.mark.sl4
class TestCartBadge:
    @pytest.mark.smoke
    def test_adding_a_product_makes_the_cart_badge_say_1(
        self,
        catalogue: CataloguePage,
    ) -> None:
        # Act
        catalogue.add_to_cart("Cable Organizer")

        # Assert
        expect(catalogue.header.cart_count).to_have_text("1")


@pytest.mark.sl4
class TestCartLines:
    def test_removing_desk_mat_leaves_cable_organizer(
        self,
        page: Page,
    ) -> None:
        # Arrange: two lines in the page's cart, added through the API
        cable_item_id = add_to_cart(page.request, 10)
        add_to_cart(page.request, 11)
        page.goto("/cart")
        cart_table = CartTable(page)

        # Act
        cart_table.remove("Desk Mat")

        # Assert
        expect(cart_table.row("Cable Organizer")).to_have_count(1)
        expect(cart_table.row("Desk Mat")).to_have_count(0)

        # Clean up
        removed = CartApi(page.request).remove(cable_item_id)
        expect_status(removed, 200)


class TestWhenTheCartCannotLoad:
    def test_a_cart_answer_of_500_says_so(self, page: Page) -> None:
        # Arrange: answer the page's request for the cart with a 500
        page.route(
            "**/api/v1/cart",
            lambda route: route.fulfill(status=500),
        )

        # Act
        page.goto("/cart")

        # Assert
        expect(
            page.get_by_text("Something went wrong. Please try again.")
        ).to_be_visible()
        expect(page.get_by_role("heading", name="Your cart")).to_have_count(0)

    def test_a_cart_request_with_no_answer_says_so(self, page: Page) -> None:
        # Arrange: fail the page's request for the cart, as a lost connection
        page.route("**/api/v1/cart", lambda route: route.abort())

        # Act
        page.goto("/cart")

        # Assert
        expect(
            page.get_by_text(
                "The shop did not answer. Check your connection."
            )
        ).to_be_visible()
        expect(page.get_by_role("heading", name="Your cart")).to_have_count(0)
