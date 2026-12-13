from pathlib import Path
from xml.etree import ElementTree

from scripts.summary import summary, verdicts

# scripts/summary.py tells a run on its Summary page (lesson A2.12). With
# --reruns, pytest writes a <testcase> for every time a test ran, and a
# run before the last one shows no failure. These tests open no browser.
RERUN_TWICE = """
<testsuites><testsuite name="pytest" tests="2">
  <testcase classname="tests.ui.test_cart" name="test_badge" time="0.4"/>
  <testcase classname="tests.ui.test_cart" name="test_badge" time="0.3"/>
  <testcase classname="tests.ui.test_cart" name="test_lines" time="0.4"/>
  <testcase classname="tests.ui.test_cart" name="test_lines" time="0.4">
    <failure message="AssertionError: Locator expected">trace</failure>
  </testcase>
</testsuite></testsuites>
"""


def test_a_test_that_passed_only_when_it_ran_again_is_flaky() -> None:
    results = verdicts(ElementTree.fromstring(RERUN_TWICE))
    assert results["tests.ui.test_cart::test_badge"] == ("flaky", "")


def test_a_test_that_failed_when_it_ran_again_is_failed() -> None:
    results = verdicts(ElementTree.fromstring(RERUN_TWICE))
    assert results["tests.ui.test_cart::test_lines"] == (
        "failed",
        "AssertionError: Locator expected",
    )


# Two shards of one run, each in a file of its own (lesson A2.14)
SHARD_1 = """
<testsuites><testsuite name="pytest" tests="1" time="9.5">
  <testcase classname="tests.ui.test_cart" name="test_badge" time="9.4"/>
</testsuite></testsuites>
"""
SHARD_2 = """
<testsuites><testsuite name="pytest" tests="2" time="7.0">
  <testcase classname="tests.api.test_cart" name="test_add" time="3.0"/>
  <testcase classname="tests.api.test_cart" name="test_remove" time="3.9">
    <failure message="AssertionError: 200 != 204">trace</failure>
  </testcase>
</testsuite></testsuites>
"""


def test_the_shards_are_told_as_one_run(tmp_path: Path) -> None:
    first = tmp_path / "junit-1.xml"
    first.write_text(SHARD_1)
    second = tmp_path / "junit-2.xml"
    second.write_text(SHARD_2)
    told = summary([first, second]).splitlines()
    assert told[0] == "## The tests are red"
    # Two passed and one failed, in the time of the slower shard
    assert told[4] == "| 2 | 1 | 0 | 0 | 9.5 |"
