import pytest
from playwright.sync_api import BrowserContext, expect

from shoplab_suite.settings import settings

# How every run is set up, as playwright.config.ts in the TypeScript
# suite: plugins, settings, the browser and its deadlines. The fixtures
# that build the suite's parts are in the conftest.py files under tests/
# (lesson A2.2).

# Plugins of the suite's own, loaded before any test is collected:
# random numbers from a seed (lesson A2.1), the quarantine check,
# --fail-on-flaky across workers (lesson A2.9), the failed page in the
# report (lesson A2.11), and --update-baselines (lesson A2.15)
pytest_plugins = [
    "shoplab_suite.plugins.seed",
    "shoplab_suite.plugins.quarantine",
    "shoplab_suite.plugins.flaky",
    "shoplab_suite.plugins.evidence",
    "shoplab_suite.plugins.visual",
]

# Every retrying assertion keeps reading for 5 seconds, as
# expect: { timeout: 5_000 } in the TypeScript suite's config (lesson 5.5)
expect.set_options(timeout=5_000)


# pytest-playwright has its own ways to name the shop, --base-url and
# PYTEST_BASE_URL. The base_url fixture below no longer reads them, so
# stop a run that uses one rather than test another shop.
def pytest_configure(config: pytest.Config) -> None:
    if config.getoption("base_url"):
        raise pytest.UsageError(
            "Name the shop with SHOPLAB_URL or SHOPLAB_ENV, not --base-url "
            "or PYTEST_BASE_URL (shoplab_suite/settings.py)",
        )


# The shop every page and request goes to, from the settings, as baseURL
# in the TypeScript suite's config. It takes the place of
# pytest-playwright's own base_url fixture (lesson A2.5).
@pytest.fixture(scope="session")
def base_url() -> str:
    return str(settings.url)


# A remote browser, as connectOptions in the TypeScript suite's config
# (lessons 2.8.8 and A2.15). pytest-playwright connects every browser to
# the server this fixture names, and starts one here when it gives None.
# expose_network sends the browser's requests for localhost back to this
# computer, so a browser in a container still reaches a local shop.
@pytest.fixture(scope="session")
def connect_options() -> dict[str, str] | None:
    if settings.browser_server is None:
        return None
    return {
        "endpoint": settings.browser_server,
        "expose_network": "<loopback>",
    }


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
