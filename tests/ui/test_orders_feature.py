from playwright.sync_api import Page, expect
from pytest_bdd import given, parsers, scenarios, then, when

from shoplab_suite.helpers.cart import add_to_cart
from shoplab_suite.helpers.customers import Customer

# Every scenario of features/orders.feature becomes a test of this
# module when pytest imports it (lesson A2.3)
scenarios("orders.feature")

# The steps. Each one is a fixture, found by its keyword and words.
# A step asks for other fixtures by name, as a test does.


@given("Ana has placed an order for a Desk Mat")
def ana_has_placed_an_order(page: Page, customer: Customer) -> None:
    add_to_cart(customer.request, 11)
    page.goto("/checkout")
    page.get_by_label("Phone").fill("+44 20 7946 0000")
    page.get_by_label("Address").fill("1 Test Street")
    page.get_by_label("City").fill("London")
    page.get_by_label("Postcode").fill("SW1A1AA")
    page.get_by_role("button", name="Place Order").click()
    page.get_by_test_id("order-status").wait_for()


@when("she cancels the order")
def she_cancels_the_order(page: Page) -> None:
    page.get_by_role("button", name="Cancel Order").click()


@then(parsers.parse('the order says "{status}"'))
def the_order_says(page: Page, status: str) -> None:
    expect(page.get_by_test_id("order-status")).to_have_text(status)
