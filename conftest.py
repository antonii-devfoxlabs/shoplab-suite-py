import os
from collections.abc import Iterator

import pytest
from dotenv import load_dotenv
from playwright.sync_api import (
    APIRequestContext,
    BrowserContext,
    Playwright,
    expect,
)

from helpers.customers import CUSTOMER_FILE, sign_up_customer

# Plugins of the suite's own, loaded before any test is collected:
# random numbers from a seed (lesson A2.1)
pytest_plugins = ["plugins.seed"]

# Read the settings in .env, if there is one. A setting typed in the
# terminal wins over the same one in the file.
load_dotenv(".env")

# Every retrying assertion keeps reading for 5 seconds, as
# expect: { timeout: 5_000 } in the TypeScript suite's config (lesson 5.5)
expect.set_options(timeout=5_000)


@pytest.fixture(scope="session")
def browser_context_args(
    browser_context_args: dict[str, object],
) -> dict[str, object]:
    # Every page in one language, whatever the computer speaks, as
    # locale: "en-US" in the TypeScript suite's config (lesson 4.8)
    return {**browser_context_args, "locale": "en-US"}


@pytest.fixture
def context(context: BrowserContext) -> BrowserContext:
    # Every action may take 10 seconds and every navigation 15, as
    # actionTimeout and navigationTimeout in the TypeScript suite (5.5)
    context.set_default_timeout(10_000)
    context.set_default_navigation_timeout(15_000)
    return context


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


@pytest.fixture(scope="session")
def shared_customer(playwright: Playwright, base_url: str) -> None:
    # Once per worker: sign in the shared customer, and save the
    # signed-in state to the worker's file, like tests/auth.setup.ts
    # (lessons 7.5, 7.7 and A1.17). A session fixture cannot ask for
    # api_request: it is made for each test. So this fixture makes a
    # request context of its own.
    request_context = playwright.request.new_context(base_url=base_url)
    email = os.environ.get("SHOPLAB_CUSTOMER_EMAIL")
    if email:
        # An account that already exists: its password comes from the
        # settings, never from the code
        password = os.environ.get("SHOPLAB_CUSTOMER_PASSWORD")
        if not password:
            raise RuntimeError(
                "SHOPLAB_CUSTOMER_PASSWORD is empty; see .env.example",
            )
        sign_in = request_context.post(
            "/api/v1/auth/sign-in",
            data={"email": email, "password": password},
        )
        assert sign_in.status == 200
    else:
        # No account in the settings: sign up a new invented customer
        sign_up_customer(request_context)
    request_context.storage_state(path=CUSTOMER_FILE)
    request_context.dispose()
