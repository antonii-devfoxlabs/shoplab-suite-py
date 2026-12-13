# The Level 1 checklist, for the Python suite

The whole suite, read against what Level 1 of the course promises: the
list of shoplab-suite's `docs/level-1-checklist.md` (lesson 10.9), with
the evidence pytest, Ruff and mypy give. Read the suite against it at
the end of Part 1 of Bonus A, and whenever you change it a lot.

Every line has its evidence: a command to run, or a file to read. Trust
the evidence, not the colour of the last run. And make sure each piece
of evidence can say no: break it once, and watch it change.

## 1. It runs, all of it

- [ ] The four checks of the README pass, in order: `uv run ruff check`,
      `uv run ruff format --check`, `uv run mypy .` and `uv run pytest`.
- [ ] The summary counts as many tests as the last line of
      `uv run pytest --collect-only -q`.

## 2. It finds elements in a way that survives change

- [ ] These two commands print nothing: no place in a list, and no CSS,
      as shoplab-suite's `docs/locator-strategy.md` asks. `-F` searches
      for the text as written: a `.` is a dot, not any character.

  ```bash
  git grep -n -F -e ".first" -e ".last" -e ".nth(" tests pages components
  ```

  ```bash
  git grep -n ".locator(" tests pages components
  ```

## 3. It waits without a sleep

- [ ] `uv run ruff check` passes: it refuses `time.sleep`. And
      `uv run pytest` passes `tests/test_code_rules.py`, which refuses
      a fixed `wait_for_timeout`, `page.pause()` and a comment that
      silences a check.

## 4. Every test controls its own state and data

- [ ] `uv run pytest --count=2` passes. Each test runs a second time,
      and meets what its first run left.
- [ ] `-n auto` is in `addopts` in `pyproject.toml`, and the suite still
      passes: every test stands on its own, on any worker.

## 5. The suite is built from page objects

- [ ] Read every line this command prints. None finds a part of the
      page that a page object or a component already holds. Words the
      test expects, such as an error message, stay in the test.

  ```bash
  git grep -n "page.get_by" tests
  ```

## 6. A red test leaves what a diagnosis needs

- [ ] `addopts` in `pyproject.toml` keeps a screenshot and a trace of
      every failed test, and writes the report's results (an HTML
      report until lesson A2.11, Allure since). pytest never retries
      on your computer, so a red shows the first time.
- [ ] shoplab-suite's `docs/bug-report.md` says how to report a red
      that is the shop's fault.

## 7. It runs in a pipeline on every push, in parallel, with a report

- [ ] The last run on the **Actions** tab is green. Its log says how
      many workers ran the tests, and the run kept `pytest-report`.
- [ ] Its counts are the ones you expect. On GitHub, the tests that
      sign up a customer are skipped, unless `SHOPLAB_ALLOW_SIGN_UP` is
      `yes`. Any other skipped test is a question to answer.
