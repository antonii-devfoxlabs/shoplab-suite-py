from collections.abc import Iterator

import pytest
from playwright.sync_api import APIRequestContext, Playwright

from shoplab_suite.api.accounts_api import AccountsApi
from shoplab_suite.api.expect_status import expect_status
from shoplab_suite.helpers.customers import (
    CUSTOMER_FILE,
    Customer,
    cancel_open_orders,
    sign_up_customer,
    skip_without_accounts,
)
from shoplab_suite.settings import settings

# The fixtures every test can ask for, page tests and API tests alike,
# as fixtures/customers.ts in the TypeScript suite (lesson 2.2.6). Each
# builds one part from the parts it asks for. tests/ui/conftest.py adds
# the page parts, and swaps one part for the page tests.


@pytest.fixture
def api_request(
    playwright: Playwright,
    base_url: str,
) -> Iterator[APIRequestContext]:
    # Requests to the shop with no browser, and cookies of their own, as
    # the request fixture of Playwright Test (lesson 6.2)
    request_context = playwright.request.new_context(base_url=base_url)
    yield request_context
    request_context.dispose()


@pytest.fixture
def customer_request(api_request: APIRequestContext) -> APIRequestContext:
    # The request the customer signs up on, and stays signed in on: the
    # test's own, with no browser. tests/ui/conftest.py swaps in the
    # page's own request.
    return api_request


@pytest.fixture
def customer(customer_request: APIRequestContext) -> Iterator[Customer]:
    # Setup: a new invented customer, signed in, with no orders
    email = sign_up_customer(customer_request)

    # The test runs here
    yield Customer(email, customer_request)

    # Teardown: cancel every order the test left open
    cancel_open_orders(customer_request)


@pytest.fixture(scope="session")
def shared_customer(playwright: Playwright, base_url: str) -> None:
    # Once per worker: sign in the shared customer, and save the
    # signed-in state to the worker's file, like tests/auth.setup.ts
    # (lessons 7.5, 7.7 and A1.17). A session fixture cannot ask for
    # api_request: it is made for each test. So this fixture makes a
    # request context of its own.
    skip_without_accounts()
    request_context = playwright.request.new_context(base_url=base_url)
    email = settings.customer_email
    if email:
        # An account that already exists: its password comes from the
        # settings, never from the code
        password = settings.customer_password
        if password is None:
            raise RuntimeError(
                "SHOPLAB_CUSTOMER_PASSWORD is empty; see .env.example",
            )
        sign_in = AccountsApi(request_context).sign_in(
            email,
            password.get_secret_value(),
        )
        expect_status(sign_in, 200)
    else:
        # No account in the settings: sign up a new invented customer
        sign_up_customer(request_context)
    request_context.storage_state(path=CUSTOMER_FILE)
    request_context.dispose()
