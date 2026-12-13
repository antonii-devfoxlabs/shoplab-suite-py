# Reports

What a run tells people and machines, as the TypeScript suite's
`docs/pipeline.md`, "The report", does there (lessons 2.8.4, A2.11
and A2.12).

## Two readers

- **Machines** read JUnit XML, `report/junit.xml`, which pytest writes
  itself (`--junitxml` in `addopts`). It is an old, plain format: one
  `<testcase>` per test, with a `<failure>` or a `<skipped>` inside.
  Most CI servers read it, and so does `scripts/summary.py`.
- **People** read the Allure report. allure-pytest writes what each
  test did to `report/allure-results/`, steps and attachments
  included, and Allure Report turns that folder into one HTML file,
  `report/allure/index.html`, that opens with a double-click.

## Why Allure, not pytest-html

Lesson A1.18 gave the suite pytest-html. Lesson A2.11 swapped it for
Allure, for what the suite needs from a report:

| Needs                         | pytest-html | Allure                                  |
| ----------------------------- | ----------- | --------------------------------------- |
| Named steps                   | No          | `allure.step`                           |
| Attachments                   | Yes         | `allure.attach`                         |
| History over runs             | No          | `historyPath` in `allurerc.yaml`        |
| Results of many runs joined   | No          | One folder of results, from any machine |
| One file to open              | Yes         | Yes, `singleFile` in `allurerc.yaml`    |
| What else it needs            | Nothing     | Node.js, to write the report            |

The cost is Node.js beside Python. Allure Report 3 is a Node.js
program, so `npx` runs it; Allure Report 2 needs Java instead.

## On your computer

Every `uv run pytest` writes both records and empties the results
first. To see the report, write it, then double-click
`report/allure/index.html`:

```bash
npx --yes allure@3.34.1 generate --clean
```

`generate` reads `allurerc.yaml`: where the results are, where the
report goes, and the history file. Each `generate` adds a line to
`report/history.jsonl`, so the next report shows each test's last
runs, up to 30.

## In the pipeline

Lesson A2.12. The test job writes the run's Summary page with `scripts/summary.py`,
then the Allure report, with `main`'s history from the branch
`history`, and keeps the report and `test-results/` as the artifact
`allure-report`. After a push and every night, the job `history` adds
that run's line to the branch `history`. It is the only job whose
token can write, and it installs nothing.

## Not translated

The TypeScript suite's notice (`scripts/notify.ts`) and its rota
(`config/triage.ts`, lesson 2.8.5) belong to the team, not to the
runner. The team keeps one of each. The person on duty reads this
suite's summary and history the same way.
