import uuid
from dataclasses import dataclass

import pytest
from playwright.sync_api import APIRequestContext

from shoplab_suite.api.accounts_api import AccountsApi, SignUpDetails
from shoplab_suite.api.expect_status import expect_status
from shoplab_suite.api.orders_api import OrdersApi, read_orders
from shoplab_suite.settings import runs_on_ci, settings, worker_id

# The password of every customer the suite signs up. A test that signs
# in again reads it from here, so the copies always stay the same.
CUSTOMER_PASSWORD = "practice-only"

# The shared customer's signed-in state is saved to this file, and the
# signed-in tests read it. Git leaves it out: it holds a session cookie.
# Each worker signs in a customer of its own, so each has a file of its
# own: two workers never write the same file.
CUSTOMER_FILE = f"playwright/.auth/customer-{worker_id}.json"


# A test's own customer, signed in: their email, and the request context
# that is signed in as them. The customer fixture in tests/conftest.py
# hands one to a test. The type lives here, not in a conftest.py, because
# a test imports it, and nothing imports a conftest.py (lesson A2.2).
@dataclass
class Customer:
    email: str
    request: APIRequestContext


# A CI server signs nobody up unless its repository says it may. It
# runs on every push, and each run would leave a new customer on a shop
# other learners share (lessons 10.3 and A1.18).
def skip_sign_up_on_ci_unless_allowed() -> None:
    if runs_on_ci and settings.allow_sign_up != "yes":
        pytest.skip(
            "signs up a customer; on CI only when SHOPLAB_ALLOW_SIGN_UP "
            "is yes",
        )


# A shop with no accounts, such as the services, can neither sign a
# customer up nor sign one in. A test that needs a customer is skipped
# there with the reason, not left to fail on the sign-up (lesson 2.5.10).
def skip_without_accounts() -> None:
    if settings.accounts == "none":
        pytest.skip("needs a customer; this shop has no accounts")


# A new invented customer, with an email no other test has used. Every
# test that signs up starts here, so on CI it is skipped here too.
def new_customer() -> SignUpDetails:
    skip_without_accounts()
    skip_sign_up_on_ci_unless_allowed()
    return SignUpDetails(
        first_name="Ana",
        last_name="Lopez",
        email=f"ana.{uuid.uuid4()}@example.com",
        password=CUSTOMER_PASSWORD,
    )


# Signs up a new invented customer through the API. The shop signs them
# in at once, in the request context that sent the sign-up.
def sign_up_customer(api_request: APIRequestContext) -> str:
    customer = new_customer()
    response = AccountsApi(api_request).sign_up(customer)
    expect_status(response, 201)
    return customer.email


# Cancels every order of the signed-in customer that can still be
# cancelled
def cancel_open_orders(api_request: APIRequestContext) -> None:
    orders_api = OrdersApi(api_request)
    response = orders_api.list()
    expect_status(response, 200)
    for order in read_orders(response):
        if order.can_cancel:
            cancelled = orders_api.cancel(order.id)
            expect_status(cancelled, 200)
