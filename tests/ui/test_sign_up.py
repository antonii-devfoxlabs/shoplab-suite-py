import pytest
from playwright.sync_api import Page, expect

from shoplab_suite.helpers.customers import new_customer


@pytest.mark.sl1
def test_a_new_customer_can_sign_up(page: Page) -> None:
    # Arrange
    customer = new_customer()
    page.goto("/sign-up")
    page.get_by_label("First name").fill(customer["firstName"])
    page.get_by_label("Last name").fill(customer["lastName"])
    page.get_by_label("Email").fill(customer["email"])
    page.get_by_label("Password").fill(customer["password"])

    # Act
    page.get_by_role("button", name="Create Account").click()

    # Assert
    expect(page).to_have_url("/catalogue")
