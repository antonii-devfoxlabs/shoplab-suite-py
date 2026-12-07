import pytest
from playwright.sync_api import Page, expect

from helpers.cart import add_to_cart


@pytest.mark.sl4
class TestCartBadge:
    @pytest.mark.smoke
    def test_adding_a_product_makes_the_cart_badge_say_1(
        self,
        page: Page,
    ) -> None:
        # Act
        page.goto("/catalogue")
        (
            page.get_by_role("listitem")
            .filter(has_text="Cable Organizer")
            .get_by_role("button", name="Add to Cart")
            .click()
        )

        # Assert
        expect(page.get_by_label("items in the cart")).to_have_text("1")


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
        cart_rows = page.get_by_role("table").get_by_role("row")

        # Act
        (
            cart_rows.filter(has_text="Desk Mat")
            .get_by_role("button", name="Remove")
            .click()
        )

        # Assert
        expect(cart_rows.filter(has_text="Cable Organizer")).to_have_count(1)
        expect(cart_rows.filter(has_text="Desk Mat")).to_have_count(0)

        # Clean up
        removed = page.request.delete(f"/api/v1/cart/items/{cable_item_id}")
        assert removed.status == 200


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
