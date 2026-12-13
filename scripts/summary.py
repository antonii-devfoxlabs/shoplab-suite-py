import sys
from pathlib import Path
from xml.etree import ElementTree

# The run, told on its Summary page on GitHub, as scripts/summary.ts in
# the TypeScript suite (lessons 2.8.4 and A2.12). It reads the JUnit XML
# that pytest writes for machines and prints Markdown:
#
#   uv run python scripts/summary.py report/junit.xml
#
# A run split into shards has one file per shard: name them all, and
# the summary tells them as one run (lesson A2.14). The pipeline adds
# what it prints to the file $GITHUB_STEP_SUMMARY.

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


# The seconds one file's run took: pytest writes them on its <testsuite>
def seconds_of(run: ElementTree.Element) -> float:
    return sum(
        float(suite.get("time", "0")) for suite in run.iter("testsuite")
    )


def summary(junits: list[Path]) -> str:
    shards = [ElementTree.parse(junit).getroot() for junit in junits]
    # One run made of every shard's file. A test runs in one shard only,
    # so all of its <testcase> elements are in one file
    run = ElementTree.Element("testsuites")
    for shard in shards:
        run.extend(shard.iter("testsuite"))
    results = verdicts(run)
    counts = [
        sum(1 for kept, _ in results.values() if kept == verdict)
        for verdict in VERDICTS
    ]
    # The shards run at once, so the run takes as long as the slowest one
    seconds = max(seconds_of(shard) for shard in shards)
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
    print(summary([Path(name) for name in sys.argv[1:]]))
