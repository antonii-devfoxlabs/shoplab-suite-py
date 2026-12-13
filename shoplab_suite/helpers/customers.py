import uuid
from dataclasses import dataclass

import allure
import pytest
from playwright.sync_api import APIRequestContext

from shoplab_suite.api.accounts_api import AccountsApi, SignUpDetails
from shoplab_suite.api.cart_api import CartApi, read_cart
from shoplab_suite.api.expect_status import expect_status
from shoplab_suite.api.orders_api import (
    OrderRequest,
    OrdersApi,
    read_orders,
)
from shoplab_suite.helpers.account_pool import (
    PoolAccount,
    Role,
    has_account_pool,
    worker_account,
    worker_number,
)
from shoplab_suite.settings import runs_on_ci, settings, worker_id

# The password of every customer the suite signs up. A test that signs
# in again reads it from here, so the copies always stay the same.
CUSTOMER_PASSWORD = "practice-only"

# The shared customer's signed-in state is saved to this file, and the
# signed-in tests read it. Git leaves it out: it holds a session cookie.
# Each worker signs in a customer of its own, so each has a file of its
# own: two workers never write the same file.
CUSTOMER_FILE = f"playwright/.auth/customer-{worker_id}.json"


# A test's own customer, signed in: their email and password, and the
# request context that is signed in as them. The customer fixture in tests/conftest.py
# hands one to a test. The type lives here, not in a conftest.py, because
# a test imports it, and nothing imports a conftest.py (lesson A2.2).
@dataclass
class Customer:
    email: str
    password: str
    request: APIRequestContext


# A CI server signs nobody up unless its repository says it may. It
# runs on every push, and each run would leave a new customer on a shop
# other learners share (lessons 10.3 and A1.18).
def sign_up_allowed() -> bool:
    return not runs_on_ci or settings.allow_sign_up == "yes"


# A test that signs up is skipped where signing up is not allowed
def skip_sign_up_on_ci_unless_allowed() -> None:
    if not sign_up_allowed():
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
    with allure.step("sign up a new invented customer"):
        response = AccountsApi(api_request).sign_up(customer)
        expect_status(response, 201)
        return customer.email


# Signs in to an account that is already on the shop
def sign_in_to(api_request: APIRequestContext, account: PoolAccount) -> None:
    with allure.step(f"sign in to {account.email}"):
        response = AccountsApi(api_request).sign_in(
            account.email,
            account.password,
        )
        if response.status == 401:
            pytest.fail(
                f"{account.email} cannot sign in: the pool has no such "
                "account. Run the suite once where it may sign up, and "
                "the account_pool fixture makes the missing ones.",
            )
        expect_status(response, 200)


# A customer no other test uses while this test runs, signed in on the
# request context: this worker's account for the role when there is a
# pool, and a new invented customer when there is none
def sign_in_own_customer(
    api_request: APIRequestContext,
    role: Role,
    shard: int | None,
) -> PoolAccount:
    skip_without_accounts()
    if not has_account_pool:
        email = sign_up_customer(api_request)
        return PoolAccount(email, CUSTOMER_PASSWORD)
    # The worker's number and the shard pick its accounts, as
    # parallelIndex and config.shard do in the TypeScript suite
    account = worker_account(worker_number(worker_id), role, shard)
    sign_in_to(api_request, account)
    return account


# Leaves the signed-in customer's cart empty. An order takes every line
# out of the cart at once, whatever the test left there, so what is left
# is placed as an order here, and cancel_open_orders cancels it.
def place_what_is_left_in_the_cart(api_request: APIRequestContext) -> None:
    with allure.step("place what the test left in the cart"):
        response = CartApi(api_request).read()
        expect_status(response, 200)
        if read_cart(response).lines:
            placed = OrdersApi(api_request).place(
                OrderRequest(
                    delivery_method="courier",
                    full_name="Ana Lopez",
                    phone="+44 20 7946 0000",
                    address_line="1 Test Street",
                    city="London",
                    postcode="SW1A1AA",
                    idempotency_key=f"order-{uuid.uuid4()}",
                ),
            )
            expect_status(placed, 201)


# Cancels every order of the signed-in customer that can still be
# cancelled
def cancel_open_orders(api_request: APIRequestContext) -> None:
    with allure.step("cancel the customer's open orders"):
        orders_api = OrdersApi(api_request)
        response = orders_api.list()
        expect_status(response, 200)
        for order in read_orders(response):
            if order.can_cancel:
                cancelled = orders_api.cancel(order.id)
                expect_status(cancelled, 200)
