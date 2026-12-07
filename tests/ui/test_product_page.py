import pytest
from playwright.sync_api import BrowserContext, Page, expect


@pytest.mark.sl4
def test_choosing_3_desk_mats_makes_the_badge_say_3(page: Page) -> None:
    # Arrange
    page.goto("/products/11")

    # Act
    page.get_by_label("Quantity").fill("3")
    page.get_by_role("button", name="Add to Cart").click()

    # Assert
    expect(page.get_by_label("items in the cart")).to_have_text("3")


@pytest.mark.sl4
def test_adding_desk_mat_puts_one_line_in_the_cart(page: Page) -> None:
    # Arrange
    page.goto("/products/11")

    # Act
    with page.expect_response(
        lambda response: (
            response.request.method == "POST"
            and "/api/v1/cart/items" in response.url
        )
    ) as add_answered:
        page.get_by_label("Quantity").fill("1")
        page.get_by_role("button", name="Add to Cart").click()
    add_response = add_answered.value
    page.goto("/cart")

    # Assert
    assert add_response.status == 201
    desk_mat_rows = page.get_by_role("row").filter(has_text="Desk Mat")
    expect(desk_mat_rows).to_have_count(1)


def test_desk_mat_opens_in_a_new_tab(
    page: Page,
    context: BrowserContext,
) -> None:
    # Arrange
    page.goto("/catalogue")

    # Act
    with context.expect_page() as tab_opened:
        (
            page.get_by_role("listitem")
            .filter(has_text="Desk Mat")
            .get_by_role("link")
            .click(modifiers=["ControlOrMeta"])
        )
    product_tab = tab_opened.value

    # Assert
    heading = product_tab.get_by_role("heading", level=1)
    expect(heading).to_have_text("Desk Mat")
