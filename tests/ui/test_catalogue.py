from playwright.sync_api import Page, expect


def test_searching_for_desk_shows_the_three_desk_products(page: Page) -> None:
    # Arrange
    page.goto("/catalogue")

    # Act
    page.get_by_label("Search by name").fill("Desk")
    page.get_by_role("button", name="Search").click()

    # Assert
    products = page.get_by_role("listitem")
    expect(products).to_have_count(3)
    expect(products.filter(has_text="Desk Clock")).to_be_visible()


def test_searching_for_teapot_shows_no_products(page: Page) -> None:
    # Arrange
    page.goto("/catalogue")

    # Act
    page.get_by_label("Search by name").fill("Teapot")
    page.get_by_role("button", name="Search").click()

    # Assert
    expect(page.get_by_text("No products match")).to_be_visible()
    expect(page.get_by_role("listitem")).to_have_count(0)
