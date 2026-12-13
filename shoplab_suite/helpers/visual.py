from collections.abc import Sequence
from io import BytesIO
from pathlib import Path
from typing import Protocol

import allure
import pytest
from PIL import Image
from pixelmatch.contrib.PIL import pixelmatch
from playwright.sync_api import Locator, Page

from shoplab_suite.settings import settings

# A pixel counts as different past this colour distance, as threshold in
# the TypeScript suite's visual project. pixelmatch measures colour the
# way Playwright Test does, so 0.1 means the same in both (lesson 2.9.2)
THRESHOLD = 0.1

# A screenshot is compared only with a baseline drawn the same way: by
# the Linux browser of scripts/browser_server.py, on every machine. Your
# own computer's browser draws text with its own fonts (lesson 2.9.1)
needs_browser_server = pytest.mark.skipif(
    settings.browser_server is None,
    reason="draws in the browser server's browser; run "
    "uv run python scripts/browser_server.py",
)


# What the visual tests' fixture expect_screenshot hands them: the check
# with the baselines' folder, the test's folder and --update-baselines
# already filled in (tests/visual/conftest.py)
class ExpectScreenshot(Protocol):
    def __call__(
        self,
        page: Page,
        name: str,
        *,
        full_page: bool = False,
        mask: Sequence[Locator] = (),
    ) -> None: ...


# The pauses Playwright Test takes before each screenshot while a page
# may still change: 0, 100, 250 and 500 ms, then a second each time,
# until expect's 5 seconds are used up (lesson 2.9.1)
PAUSES_MS = [0, 100, 250, 500, 1000, 1000, 1000, 1000]


def take(page: Page, *, full_page: bool, mask: Sequence[Locator]) -> bytes:
    return page.screenshot(
        full_page=full_page, animations="disabled", caret="hide", mask=mask
    )


# How many pixels differ past the threshold. A diff is drawn into
# diff_image: every counted pixel in red on a faded copy of the page.
def different_pixels(
    actual: Image.Image, expected: Image.Image, diff_image: Image.Image
) -> int:
    return pixelmatch(actual, expected, diff_image, threshold=THRESHOLD)


# The helper assertion of toHaveScreenshot (lessons A2.6 and A2.15), with
# its waiting: a screenshot that matches the baseline passes at once;
# one that differs is taken again after a pause, until it matches, or
# until two in a row are the same, so the page has stopped changing. A
# missing baseline is written from such a stable screenshot, and the
# test fails, so a person looks at the picture before it goes into Git.
def expect_screenshot(
    page: Page,
    baseline: Path,
    *,
    output: Path,
    update: bool,
    full_page: bool = False,
    mask: Sequence[Locator] = (),
) -> None:
    __tracebackhide__ = True
    expected = Image.open(baseline) if baseline.exists() else None
    pauses = list(PAUSES_MS)
    previous = b""
    different = 0
    while pauses:
        page.wait_for_timeout(pauses.pop(0))
        current = take(page, full_page=full_page, mask=mask)
        actual = Image.open(BytesIO(current))
        diff_image = Image.new("RGBA", actual.size)
        if expected is not None and not update:
            if actual.size != expected.size:
                pytest.fail(
                    f"The screenshot is {actual.size}, the baseline "
                    f"{expected.size}: {baseline}"
                )
            different = different_pixels(actual, expected, diff_image)
            if different == 0:
                return
        if current == previous:
            break
        previous = current
    else:
        pytest.fail("No two screenshots in a row were the same")
    if expected is None or update:
        baseline.parent.mkdir(parents=True, exist_ok=True)
        baseline.write_bytes(current)
        if not update:
            pytest.fail(f"No baseline yet: wrote {baseline}. Look at it.")
        return
    output.mkdir(parents=True, exist_ok=True)
    pictures = {"actual": actual, "expected": expected, "diff": diff_image}
    for name, picture in pictures.items():
        path = output / f"{baseline.stem}-{name}.png"
        picture.save(path)
        allure.attach(
            path.read_bytes(),
            name=name,
            attachment_type=allure.attachment_type.PNG,
        )
    pytest.fail(
        f"{different} pixels are different from {baseline.name}. "
        f"Actual, expected and diff: {output}"
    )
