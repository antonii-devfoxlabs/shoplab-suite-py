import datetime
import re
from collections.abc import Generator

import pytest

# The suite's quarantine (lesson A2.9), as scripts/quarantine.ts in the
# TypeScript suite (lesson 2.6.8). A flaky test that cannot be repaired
# today carries the marker quarantine, with its owner, the issue that
# tracks it, and the date it leaves by: repaired, or deleted. The
# pipeline runs it in a job of its own, out of the run's verdict.
#
#   uv run pytest --quarantine-check
#
# lists every test in quarantine and runs none. The run is red when one
# of them names no owner, no issue or no date, when its date has passed
# or is more than two weeks away, when it is a smoke test, or when more
# than three tests are in quarantine.

# No test stays longer than two weeks from the day it is checked
LONGEST_DAYS = 14
# A quarantine that keeps growing is a second suite nobody reads
MOST_TESTS = 3
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# What the check found, kept for the end of the run
PROBLEMS = pytest.StashKey[list[str]]()


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--quarantine-check",
        action="store_true",
        help="List the tests in quarantine and check them; run no test",
    )


@pytest.hookimpl(tryfirst=True)
def pytest_cmdline_main(config: pytest.Config) -> None:
    # The check reads the tests and runs none, so it starts no workers:
    # one process collects them all and prints one list
    if config.getoption("quarantine_check"):
        config.option.numprocesses = 0


# "14 days left", "1 day left", "2 days past"
def days_word(days: int) -> str:
    unit = "day" if abs(days) == 1 else "days"
    if days < 0:
        return f"{-days} {unit} past"
    return f"{days} {unit} left"


# Every rule of the quarantine that one test breaks
def problems_of(item: pytest.Item, today: datetime.date) -> list[str]:
    marker = item.get_closest_marker("quarantine")
    if marker is None:
        return []
    owner = str(marker.kwargs.get("owner", ""))
    issue = str(marker.kwargs.get("issue", ""))
    until = str(marker.kwargs.get("until", ""))
    name = item.nodeid
    problems = []
    if owner == "":
        problems.append(f"{name}: no owner. Name the person who repairs it.")
    if issue == "":
        problems.append(f"{name}: no issue. Link what is known so far.")
    if not DATE.match(until):
        problems.append(f"{name}: no date to leave by (until=YYYY-MM-DD).")
    else:
        days = (datetime.date.fromisoformat(until) - today).days
        if days < 0:
            problems.append(
                f"{name}: its date, {until}, has passed. "
                "Repair it or delete it.",
            )
        elif days > LONGEST_DAYS:
            problems.append(
                f"{name}: {until} is more than {LONGEST_DAYS} days away.",
            )
    if item.get_closest_marker("smoke") is not None:
        problems.append(
            f"{name}: a smoke test never waits in quarantine. Repair it now.",
        )
    return problems


def pytest_collection_modifyitems(
    config: pytest.Config,
    items: list[pytest.Item],
) -> None:
    if not config.getoption("quarantine_check"):
        return
    # Today in UTC: the pipeline's clock and yours agree on the date,
    # wherever you are
    today = datetime.datetime.now(datetime.UTC).date()
    quarantined = [
        item for item in items if item.get_closest_marker("quarantine")
    ]
    problems = []
    lines = []
    for item in quarantined:
        problems.extend(problems_of(item, today))
        marker = item.get_closest_marker("quarantine")
        if marker is None:
            continue
        until = str(marker.kwargs.get("until", ""))
        left = ""
        if DATE.match(until):
            days = (datetime.date.fromisoformat(until) - today).days
            left = f" ({days_word(days)})"
        lines.append(item.nodeid)
        lines.append(
            f"  owner {marker.kwargs.get('owner', 'none')}, "
            f"until {until or 'none'}{left}, "
            f"issue {marker.kwargs.get('issue', 'none')}",
        )
    if len(quarantined) > MOST_TESTS:
        problems.append(
            f"{len(quarantined)} tests in quarantine; at most {MOST_TESTS}. "
            "Repair one first.",
        )
    lines.append(
        f"{len(quarantined)} in quarantine (at most {MOST_TESTS}), "
        f"today {today.isoformat()}",
    )
    config.stash[PROBLEMS] = problems
    reporter = config.pluginmanager.get_plugin("terminalreporter")
    if reporter is not None:
        reporter.write_line("")
        for line in lines:
            reporter.write_line(line)
        for problem in problems:
            reporter.write_line(problem, red=True)
    # The check runs no test: every test is set aside
    config.hook.pytest_deselected(items=list(items))
    items.clear()


@pytest.hookimpl(wrapper=True)
def pytest_sessionfinish(
    session: pytest.Session,
) -> Generator[None]:
    # A check with no test to run would end with exit code 5. Its own
    # verdict replaces it: 0 when every rule holds, 1 when one does not
    if session.config.getoption("quarantine_check"):
        problems = session.config.stash.get(PROBLEMS, [])
        session.exitstatus = (
            pytest.ExitCode.TESTS_FAILED if problems else pytest.ExitCode.OK
        )
    return (yield)
