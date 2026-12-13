import pytest
from playwright.sync_api import Page, expect

from shoplab_suite.helpers.cart import add_to_cart
from shoplab_suite.helpers.customers import Customer

pytestmark = pytest.mark.sl7


@pytest.fixture
def cart(customer: Customer) -> str:
    # Setup: one Desk Mat in the customer's cart. The value is the
    # product's name, as the pages show it.
    add_to_cart(customer.request, 11)
    return "Desk Mat"


# Fills every field of the checkout form with valid, invented values.
# The full name is filled in already, from the account.
def fill_checkout_form(page: Page) -> None:
    page.get_by_label("Phone").fill("+44 20 7946 0000")
    page.get_by_label("Address").fill("1 Test Street")
    page.get_by_label("City").fill("London")
    page.get_by_label("Postcode").fill("SW1A1AA")


# Every field the form needs, with the message the shop shows when it is
# empty
REQUIRED_FIELDS = [
    pytest.param("Full name", "Full name is required", id="Full name"),
    pytest.param("Phone", "Phone is required", id="Phone"),
    pytest.param("Address", "Address is required", id="Address"),
    pytest.param("City", "City is required", id="City"),
    pytest.param("Postcode", "Postcode is required", id="Postcode"),
]


def test_places_the_order_when_every_field_is_filled(
    page: Page,
    cart: str,
) -> None:
    # Arrange
    page.goto("/checkout")
    fill_checkout_form(page)

    # Act
    page.get_by_role("button", name="Place Order").click()

    # Assert
    expect(page.get_by_role("button", name="Cancel Order")).to_be_visible()
    expect(page.get_by_role("cell", name=cart)).to_be_visible()


@pytest.mark.parametrize(("label", "message"), REQUIRED_FIELDS)
def test_refuses_an_empty_field(
    page: Page,
    cart: str,
    label: str,
    message: str,
) -> None:
    # Arrange
    page.goto("/checkout")
    fill_checkout_form(page)
    page.get_by_label(label).fill("")

    # Act
    page.get_by_role("button", name="Place Order").click()

    # Assert: three things a refused form shows. Soft checks, so a red
    # lists every one that fails. A soft check's red names no line, so
    # each one says what it checks (lesson A2.6).
    expect.soft(
        page.get_by_text(message),
        "the field's message",
    ).to_be_visible()
    expect.soft(page, "the form is still open").to_have_url("/checkout")
    expect.soft(
        page.get_by_text(f"{cart} × 1"),
        "the cart still holds the product",
    ).to_be_visible()
