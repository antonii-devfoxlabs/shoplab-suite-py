from collections.abc import Iterator
from typing import Any

import pytest
from playwright.sync_api import (
    APIRequestContext,
    BrowserContext,
    Playwright,
    expect,
)

from helpers.customers import CUSTOMER_FILE, sign_up_customer

# Every retrying assertion keeps reading for 5 seconds, as
# expect: { timeout: 5_000 } in the TypeScript suite's config (lesson 5.5)
expect.set_options(timeout=5_000)


@pytest.fixture(scope="session")
def browser_context_args(
    browser_context_args: dict[str, Any],
) -> dict[str, Any]:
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
    # Once per run: sign up one invented customer and save the signed-in
    # state to the file, as tests/auth.setup.ts in the TypeScript suite
    # (lesson 7.5). A session fixture cannot ask for api_request, which
    # is made for each test, so it makes a request context of its own.
    request_context = playwright.request.new_context(base_url=base_url)
    sign_up_customer(request_context)
    request_context.storage_state(path=CUSTOMER_FILE)
    request_context.dispose()
