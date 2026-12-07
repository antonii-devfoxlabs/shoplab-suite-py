from playwright.sync_api import Page, expect


def test_catalogue_leads_from_the_empty_cart_to_the_catalogue(
    page: Page,
) -> None:
    # Arrange
    page.goto("/cart")
    expect(page.get_by_text("Your cart is empty.")).to_be_visible()

    # Act
    page.get_by_role("banner").get_by_role("link", name="Catalogue").click()

    # Assert
    expect(page).to_have_url("/catalogue")
