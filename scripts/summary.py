import sys
from pathlib import Path
from xml.etree import ElementTree

# The run, told on its Summary page on GitHub, as scripts/summary.ts in
# the TypeScript suite (lessons 2.8.4 and A2.12). It reads the JUnit XML
# that pytest writes for machines and prints Markdown:
#
#   uv run python scripts/summary.py report/junit.xml
#
# The pipeline adds what it prints to the file $GITHUB_STEP_SUMMARY.

VERDICTS = ("passed", "failed", "flaky", "skipped")


# What each test came to, and the first line of its error. With
# --reruns a test has one <testcase> for each time it ran, and every run
# before the last one shows neither a failure nor a skip, as if it had
# passed. So the last <testcase> of a name is its verdict, and a test
# that passed only when it ran again is flaky.
def verdicts(run: ElementTree.Element) -> dict[str, tuple[str, str]]:
    runs: dict[str, list[tuple[str, str]]] = {}
    for testcase in run.iter("testcase"):
        name = f"{testcase.get('classname')}::{testcase.get('name')}"
        failure = testcase.find("failure")
        if failure is None:
            failure = testcase.find("error")
        if failure is not None:
            message = failure.get("message", "").partition("\n")[0]
            outcome = ("failed", message)
        elif testcase.find("skipped") is not None:
            outcome = ("skipped", "")
        else:
            outcome = ("passed", "")
        runs.setdefault(name, []).append(outcome)
    results = {}
    for name, outcomes in runs.items():
        verdict, message = outcomes[-1]
        if verdict == "passed" and len(outcomes) > 1:
            verdict = "flaky"
        results[name] = (verdict, message)
    return results


def summary(junit: Path) -> str:
    run = ElementTree.parse(junit).getroot()
    results = verdicts(run)
    counts = [
        sum(1 for kept, _ in results.values() if kept == verdict)
        for verdict in VERDICTS
    ]
    seconds = sum(
        float(suite.get("time", "0")) for suite in run.iter("testsuite")
    )
    colour = "red" if counts[1] + counts[2] else "green"
    lines = [f"## The tests are {colour}", ""]
    lines.append("| Passed | Failed | Flaky | Skipped | Seconds |")
    lines.append("| --- | --- | --- | --- | --- |")
    lines.append(f"| {' | '.join(map(str, counts))} | {seconds:.1f} |")
    not_green = [
        (name, verdict, message)
        for name, (verdict, message) in sorted(results.items())
        if verdict in ("failed", "flaky")
    ]
    if not_green:
        lines.append("")
    for name, verdict, message in not_green:
        reason = f": {message}" if message else ""
        lines.append(f"- {verdict}: `{name}`{reason}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(summary(Path(sys.argv[1])))
