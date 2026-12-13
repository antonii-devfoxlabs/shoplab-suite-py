import pytest
from playwright.sync_api import Page, expect

from shoplab_suite.components.site_header import SiteHeader
from shoplab_suite.helpers.visual import (
    ExpectScreenshot,
    needs_browser_server,
)

# The baseline was drawn by Chromium, so the test runs in Chromium only,
# as the visual project of the TypeScript suite. A run with --browser
# firefox skips it for Firefox (lesson A2.15)
pytestmark = [needs_browser_server, pytest.mark.only_browser("chromium")]


def test_the_whole_home_page(
    page: Page, expect_screenshot: ExpectScreenshot
) -> None:
    # Act: open the page and wait until its header is complete
    page.goto("/")
    expect(SiteHeader(page).sign_in_link).to_be_visible()

    # Assert: the page, top to bottom, against its baseline
    expect_screenshot(page, "home.png", full_page=True)
