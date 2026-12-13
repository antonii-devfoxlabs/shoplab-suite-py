from playwright.sync_api import Page, expect

from shoplab_suite.components.site_header import SiteHeader


def test_catalogue_leads_from_the_empty_cart_to_the_catalogue(
    page: Page,
    header: SiteHeader,
) -> None:
    # Arrange
    page.goto("/cart")
    expect(page.get_by_text("Your cart is empty.")).to_be_visible()

    # Act
    header.open_catalogue()

    # Assert
    expect(page).to_have_url("/catalogue")
