import pytest

# --fail-on-flaky across workers (lesson A2.9). pytest-rerunfailures
# ends a run with exit code 7 when a test passed only on its rerun, but
# it looks for those tests in the process that collected them. Under
# pytest-xdist the workers collect and run the tests, and the main
# process only hears their reports, so a run with workers ends green.
# This plugin reads the same reports in the main process, names each
# flaky test at the end of the run, and keeps --fail-on-flaky's promise
# with or without workers: a test that passes only on its rerun is
# flaky, as Playwright Test's flaky, and the run stays red.


class FlakyTests:
    def __init__(self) -> None:
        self.rerun: set[str] = set()
        self.flaky: list[str] = []

    def pytest_runtest_logreport(self, report: pytest.TestReport) -> None:
        # A failed try that pytest-rerunfailures will run again reports
        # the outcome "rerun", a word pytest's own type does not list; the
        # last try reports passed or failed
        if str(report.outcome) == "rerun":
            self.rerun.add(report.nodeid)
        elif (
            report.when == "call"
            and report.passed
            and report.nodeid in self.rerun
        ):
            self.flaky.append(report.nodeid)

    def pytest_terminal_summary(
        self,
        terminalreporter: pytest.TerminalReporter,
    ) -> None:
        if not self.flaky:
            return
        terminalreporter.section("flaky: passed only on a rerun")
        for nodeid in self.flaky:
            terminalreporter.write_line(nodeid)

    @pytest.hookimpl(trylast=True)
    def pytest_sessionfinish(self, session: pytest.Session) -> None:
        fail_on_flaky = session.config.getoption("fail_on_flaky", False)
        # 7 is pytest-rerunfailures' own exit code for a flaky run
        if (
            session.exitstatus == pytest.ExitCode.OK
            and self.flaky
            and fail_on_flaky
        ):
            session.exitstatus = 7


def pytest_configure(config: pytest.Config) -> None:
    # Only the process that reports the run: a worker's reports reach it
    if not hasattr(config, "workerinput"):
        config.pluginmanager.register(FlakyTests(), "shoplab-flaky-tests")
