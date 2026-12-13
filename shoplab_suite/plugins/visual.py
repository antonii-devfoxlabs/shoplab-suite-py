import pytest

# The suite's own plugin (lesson A2.15): --update-baselines, as
# --update-snapshots in Playwright Test. pytest's documentation says to
# add an option only in a plugin or in a conftest.py at the root of the
# tests: one deeper in tests/ may be read after the command line.


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--update-baselines",
        action="store_true",
        help="write each screenshot over its baseline (lesson A2.15)",
    )
