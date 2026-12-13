import pytest
from dotenv import load_dotenv
from playwright.sync_api import BrowserContext, expect

# How every run is set up, as playwright.config.ts in the TypeScript
# suite: plugins, settings, the browser and its deadlines. The fixtures
# that build the suite's parts are in the conftest.py files under tests/
# (lesson A2.2).

# Plugins of the suite's own, loaded before any test is collected:
# random numbers from a seed (lesson A2.1)
pytest_plugins = ["shoplab_suite.plugins.seed"]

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
