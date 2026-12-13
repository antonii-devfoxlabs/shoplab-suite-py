import pytest
from playwright.sync_api import Page, expect

from shoplab_suite.helpers.customers import CUSTOMER_FILE

# Every test in this file starts signed in as the shared customer. The
# first marker makes sure the sign-in has run; the second opens each
# test's context from the file it saved. The third sends the file's
# tests to one worker, so the sign-in runs once in a run, not once on
# every worker that gets one of them (lesson A2.10).
pytestmark = [
    pytest.mark.usefixtures("shared_customer"),
    pytest.mark.browser_context_args(storage_state=CUSTOMER_FILE),
    pytest.mark.xdist_group("shared_customer"),
]


@pytest.mark.sl2
def test_account_page_shows_the_customers_name(page: Page) -> None:
    # Act
    page.goto("/account")

    # Assert
    expect(page.get_by_test_id("account-name")).to_have_text("Ana Lopez")


@pytest.mark.sl8
def test_orders_page_says_there_are_no_orders_yet(page: Page) -> None:
    # Act
    page.goto("/orders")

    # Assert
    expect(page.get_by_test_id("orders-empty")).to_have_text(
        "You have not ordered anything yet.",
    )
