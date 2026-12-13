from xml.etree import ElementTree

from scripts.summary import verdicts

# scripts/summary.py tells a run on its Summary page (lesson A2.11). With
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
