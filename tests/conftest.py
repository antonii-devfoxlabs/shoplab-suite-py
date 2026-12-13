from collections.abc import Iterator

import pytest
from filelock import FileLock
from playwright.sync_api import APIRequestContext, Playwright

from shoplab_suite.api.accounts_api import AccountsApi
from shoplab_suite.api.expect_status import expect_status
from shoplab_suite.helpers.account_pool import (
    has_account_pool,
    shared_account,
)
from shoplab_suite.helpers.customers import (
    CUSTOMER_FILE,
    Customer,
    cancel_open_orders,
    place_what_is_left_in_the_cart,
    sign_in_own_customer,
    sign_in_to,
    sign_up_allowed,
    sign_up_customer,
    skip_without_accounts,
)
from shoplab_suite.helpers.seed_pool import seed_account_pool
from shoplab_suite.settings import settings, worker_count

# The fixtures every test can ask for, page tests and API tests alike,
# as fixtures/customers.ts in the TypeScript suite (lesson 2.2.6). Each
# builds one part from the parts it asks for. tests/ui/conftest.py adds
# the page parts, and swaps one part for the page tests.


@pytest.fixture(scope="session")
def shard(pytestconfig: pytest.Config) -> int | None:
    # The shard this run is, from pytest-split's --group: 1 for the first
    # of --splits shards. None when the run is not split, as
    # config.shard?.current in the TypeScript suite (lesson A2.14)
    if pytestconfig.getoption("splits") is None:
        return None
    return int(pytestconfig.getoption("group"))


@pytest.fixture(scope="session", autouse=True)
def account_pool(
    playwright: Playwright,
    base_url: str,
    tmp_path_factory: pytest.TempPathFactory,
    worker_id: str,
    shard: int | None,
) -> None:
    # The run makes its own account pool before any test signs in. It
    # makes accounts for every worker it starts, like the TypeScript
    # suite's seed project (lesson 2.4.9). pytest has no projects, and
    # every worker runs a session fixture. So the workers take turns with
    # a lock, and only the first one seeds (lesson A2.7).
    if not has_account_pool or settings.accounts == "none":
        return
    # CI signs nobody up unless its repository allows it. There the pool
    # is seeded once, by a run on your own computer.
    if not sign_up_allowed():
        return
    # The folder every worker of this run shares: each worker's temporary
    # folder is made inside it. A run with no workers uses its own.
    run_folder = tmp_path_factory.getbasetemp()
    if worker_id != "master":
        run_folder = run_folder.parent
    seeded_mark = run_folder / "account-pool-seeded"
    with FileLock(run_folder / "account-pool.lock"):
        if seeded_mark.exists():
            return
        request_context = playwright.request.new_context(base_url=base_url)
        # A shard seeds the accounts of its own workers (lesson A2.14)
        seeded = seed_account_pool(request_context, worker_count, shard)
        request_context.dispose()
        signed_up = sum(account.signed_up for account in seeded)
        seeded_mark.write_text(
            f"{len(seeded)} accounts for {worker_count} workers, "
            f"{signed_up} of them signed up now, by {worker_id}\n",
        )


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
def customer(
    customer_request: APIRequestContext,
    shard: int | None,
) -> Customer:
    # Setup: this worker's customer from the pool, or a new invented
    # customer when there is no pool
    account = sign_in_own_customer(customer_request, "customer", shard)

    # Clean before, not after: an earlier test, or a run that stopped
    # half-way, may have left a cart line or an open order here. A
    # teardown never runs when its worker is killed, so each test starts
    # from a clean account (lesson 2.4.4)
    place_what_is_left_in_the_cart(customer_request)
    cancel_open_orders(customer_request)

    return Customer(account.email, account.password, customer_request)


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
    elif has_account_pool:
        # The pool's shared account: read by every worker, changed by none
        sign_in_to(request_context, shared_account())
    else:
        # No account in the settings: sign up a new invented customer
        sign_up_customer(request_context)
    request_context.storage_state(path=CUSTOMER_FILE)
    request_context.dispose()
