from typing import Any

import pytest
from playwright.sync_api import BrowserContext, expect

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
