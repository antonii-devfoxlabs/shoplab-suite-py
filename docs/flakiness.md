# Flaky tests in the Python suite

A flaky test is green or red with nothing changed. The TypeScript
suite's `docs/flakiness.md` holds the whole approach: measure, detect,
diagnose, repair (Level 2, Module 6). This page holds what the Python
suite does differently, and the tools it uses for it.

## Detecting: ten copies of every changed test (burn-in)

A new or changed test runs ten times before the merge. One red in the
ten and the change waits (lesson 2.6.2). Locally:

```bash
git diff --name-only --diff-filter=d upstream/main...HEAD -- "tests/*test_*.py"
uv run pytest --count=10 <the files it printed>
```

- `--count=10` is pytest-repeat's `--repeat-each=10` (lesson A1.16).
  The copies run side by side on the workers, so ten copies say
  whether a test can go red, not how often.
- pytest has no `--only-changed`. `git diff` names the test files the
  branch changed since it left main (the three dots). A change to a
  helper alone selects no test.
- The pipeline's `burn-in` job does the same on every pull request,
  after the test job is green.
- A green burn-in is not a zero rate: a test red one run in three still
  passes all ten copies about one time in sixty (lesson 2.6.2).

## Diagnosing: a new order on every run

pytest-randomly takes the tests in a new random order on every run, as
`--shuffle` does in the TypeScript suite (lesson 2.5.1). The header of
each run names the order's seed:

```text
Using --randomly-seed=2747454368
```

| To                              | Run                                         |
| ------------------------------- | ------------------------------------------- |
| Take that order again           | `uv run pytest -n 0 --randomly-seed=<seed>` |
| Take the last run's order again | `uv run pytest -n 0 --randomly-seed=last`   |
| Run in the files' own order     | `uv run pytest -p no:randomly`              |

- **No workers, or not the same order.** The seed fixes the order of
  the list. pytest-xdist hands its tests to whichever worker is free,
  so with workers, the tests that share a worker change from run to
  run. With `-n 0`, one process runs them all, in the seed's order.
- **A test red only after another test** reads something an earlier
  test on its worker left behind: a module-level dictionary, a cache
  (lesson 2.6.4). With `-n 0` and the red seed it is red every run.
- pytest-randomly also calls `random.seed()` before every test, with a
  number made from its seed and the test's id. The suite's `random` fixture does not use that module: it has
  its own `Random`, and its own seed, `--shoplab-seed` (lesson A2.1).
  The order and the data stay two dials: change one at a time.

## Repairing: a worker's kept list is a tuple

`shoplab_suite/helpers/catalogue.py` keeps each category a worker has
read. Every test of that worker gets the same object, so it is a tuple:
`.sort()` on it fails mypy, and fails at run time. A test that needs
another order calls `sorted()`, which makes a new list (lesson 2.6.6).
