import secrets
from collections.abc import Generator
from random import Random

import allure
import pytest

# The suite's own plugin (lesson A2.1): random numbers that come from a
# seed, as fixtures/random.ts and SHOPLAB_SEED in the TypeScript suite
# (lesson 2.5.4). A red prints its seed, and --shoplab-seed=<that seed>
# makes the same numbers again.

# Where a test keeps its seed until pytest writes the test's report
SEED = pytest.StashKey[int]()


def pytest_addoption(parser: pytest.Parser) -> None:
    # An option of the suite's own. Playwright Test cannot add one, so
    # the TypeScript suite reads SHOPLAB_SEED from the environment
    parser.addoption(
        "--shoplab-seed",
        type=int,
        metavar="SEED",
        help="The seed of the random fixture, as a red test printed it",
    )


def pytest_report_header(config: pytest.Config) -> str:
    # One more line in the header, at the top of every run
    seed = config.getoption("shoplab_seed")
    if seed is None:
        return "shoplab-seed: a new seed for each test"
    return f"shoplab-seed: {seed} for every test"


@pytest.fixture
def random(request: pytest.FixtureRequest) -> Random:
    # A test that wants random numbers takes this fixture, and every
    # random number it uses comes from it
    seed = request.config.getoption("shoplab_seed")
    if seed is None:
        seed = secrets.randbelow(2**32)
    request.node.stash[SEED] = seed
    # The seed goes into the report too, as testInfo.attach("seed") in
    # the TypeScript suite: a red test's page shows it (lesson A2.11)
    allure.attach(
        str(seed),
        name="seed",
        attachment_type=allure.attachment_type.TEXT,
    )
    return Random(seed)


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(
    item: pytest.Item,
) -> Generator[None, pytest.TestReport, pytest.TestReport]:
    # Wraps the hook that writes a test's report: the code before yield
    # runs before it, the code after yield once the report is written
    report = yield
    seed = item.stash.get(SEED, None)
    if report.failed and seed is not None:
        report.sections.append(
            ("shoplab-seed", f"Run it again with --shoplab-seed={seed}"),
        )
    return report
