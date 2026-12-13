from collections.abc import Sequence
from pathlib import Path

import pytest
from playwright.sync_api import Locator, Page

from shoplab_suite.helpers.visual import ExpectScreenshot
from shoplab_suite.helpers.visual import expect_screenshot as compare

# The baselines live beside the tests, one picture per screenshot. The
# name has no system in it: the browser server draws every picture,
# whatever system runs the tests (lesson A2.15)
BASELINES = Path(__file__).parent / "baselines"


# The visual tests' check, as expect(page).toHaveScreenshot(name). It
# brings what a test should not pass each time: where baselines live,
# the test's own folder for its pictures, and --update-baselines
@pytest.fixture
def expect_screenshot(
    pytestconfig: pytest.Config, output_path: str
) -> ExpectScreenshot:
    def check(
        page: Page,
        name: str,
        *,
        full_page: bool = False,
        mask: Sequence[Locator] = (),
    ) -> None:
        __tracebackhide__ = True
        compare(
            page,
            BASELINES / name,
            output=Path(output_path),
            update=bool(pytestconfig.getoption("update_baselines")),
            full_page=full_page,
            mask=mask,
        )

    return check
