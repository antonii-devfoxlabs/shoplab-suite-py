from playwright.sync_api import Page, expect


def test_adding_a_product_makes_the_cart_badge_say_1(page: Page) -> None:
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
