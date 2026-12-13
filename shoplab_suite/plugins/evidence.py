from collections.abc import Generator

import allure
import pytest
from playwright.sync_api import Page

# The suite's own plugin (lesson A2.11): the report of a failed page
# test shows the page as it was when the test failed. pytest-playwright
# saves its screenshot in test-results/, and Allure never looks there.
# Playwright Test's HTML report shows its screenshot on the test's page.


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(
    item: pytest.Item,
) -> Generator[None, pytest.TestReport, pytest.TestReport]:
    report = yield
    # Only a failure of the test's own lines, not of its fixtures
    if report.when != "call" or not report.failed:
        return report
    # Only a page test: an API test has no page to show
    page = (
        item.funcargs.get("page")
        if isinstance(item, pytest.Function)
        else None
    )
    if isinstance(page, Page):
        allure.attach(
            page.screenshot(full_page=True),
            name="the page when the test failed",
            attachment_type=allure.attachment_type.PNG,
        )
    return report
