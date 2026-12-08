from collections.abc import Iterator
from dataclasses import dataclass

import pytest
from playwright.sync_api import APIRequestContext, Page, expect

from helpers.cart import add_to_cart
from helpers.customers import cancel_open_orders, sign_up_customer

pytestmark = pytest.mark.sl7


# A new customer, signed in on the page. It holds their email and the
# page's own request context, which shares the page's cookies.
@dataclass
class Customer:
    email: str
    request: APIRequestContext


@pytest.fixture
def customer(page: Page) -> Iterator[Customer]:
    # Setup: a new invented customer, signed up through the page's
    # request context, so the page is signed in too. Placing an order
    # changes the account, so this file never uses the shared customer.
    email = sign_up_customer(page.request)

    # The test runs here
    yield Customer(email, page.request)

    # Teardown: cancel every order the test left open
    cancel_open_orders(page.request)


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

    # Assert
    expect(page.get_by_text(message)).to_be_visible()
    expect(page).to_have_url("/checkout")
    expect(page.get_by_text(f"{cart} × 1")).to_be_visible()
