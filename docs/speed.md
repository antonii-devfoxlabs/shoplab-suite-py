# Speed in the Python suite

The TypeScript suite's `docs/speed.md` holds the approach: measure
before you change, change the biggest part first, and judge by wall
time over three runs (Level 2, Module 7). This page holds what the
Python suite does differently, and the tools it uses for it.

The numbers below come from one computer on 13 December 2026: a
MacBook Pro with an M2 Pro, 12 logical cores and 16 GB, macOS 26, a
local ShopLab 1.0, other work running beside the suite. Your numbers
will differ. Measure your own, three runs each.

## Where the time goes: `--durations`

```bash
uv run pytest --durations=5
```

pytest times three phases of every test: `setup` (its fixtures),
`call` (its own lines) and `teardown`. `--durations=5` prints the five
slowest phases of the run under the summary; `--durations=0` prints
every phase that took 5 ms or more. pytest has no lanes per worker and
no totals per phase, as `scripts/profile-reporter.ts` has.

| Run                   | Wall time   | Slowest test, its `call`  |
| --------------------- | ----------- | ------------------------- |
| `-n 0`, no workers    | 20.5–21.4 s | Checkout order, 1.1–1.6 s |
| `-n auto`, 12 workers | 9.8–10.8 s  | Checkout order, 2.6–4.0 s |

Twelve workers halve the wall time, and make each test slower: twelve
browsers share twelve cores (lesson 2.7.1, test time against wall
time). The slowest `setup` rows are checkout tests: their setup signs
up a new customer, and on a worker's first page test it also starts
the browser.

## Distribution modes: `--dist`

| Mode        | Hands out                                                |
| ----------- | -------------------------------------------------------- |
| `load`      | Single tests, a few at a time to each worker             |
| `loadfile`  | A whole file at a time                                   |
| `loadscope` | A whole file, or a whole class, at a time                |
| `loadgroup` | As `load`, but every `xdist_group` goes to one worker    |
| `worksteal` | As `load`, and a free worker takes tests from a busy one |
| `each`      | Every test to every worker                               |

Wall time on 12 workers, in two sets of three runs each, an hour
apart (three runs for `loadgroup`):

| Mode        | Wall time   |
| ----------- | ----------- |
| `load`      | 10.1–11.2 s |
| `loadfile`  | 9.4–11.3 s  |
| `worksteal` | 8.9–10.7 s  |
| `loadgroup` | 9.1–11.0 s  |

The spreads overlap: the mode is not where this suite's time goes.
The suite keeps `loadgroup` (`addopts` in `pyproject.toml`) for its
one group.

## Worker groups: `xdist_group`

`tests/ui/test_account.py` carries `pytest.mark.xdist_group(
"shared_customer")`. Under `--dist loadgroup` both of its tests run on
one worker, so the `shared_customer` fixture signs in once in a run, not
once on every worker that gets one of them.

- Check a group with `-v`: every test of the group shows the same
  `[gwN]`.
- Only `loadgroup` reads the marker. Any other `--dist` on the command
  line replaces the one in `addopts`, and the group's tests spread.
- A group runs its tests one at a time, on one worker. Give a group
  only to tests that must share one. The twelve catalogue page tests in
  one group made the whole run slower: 11.3–12.9 s against 10.6–10.9 s.
- pytest-xdist 3.9.0 or later: under pytest 9.2, version 3.8.0 ignored
  the marker and gave no warning (checked 13 December 2026).

## The last failed first: `--lf` and `--ff`

| Option | Runs                                               |
| ------ | -------------------------------------------------- |
| `--lf` | Only the tests that failed in the last run (A1.16) |
| `--ff` | Those first, then every other test                 |

pytest keeps the failures in `.pytest_cache`. With workers, `--ff`
hands the failed tests out first; it does not make them end first. Our
failed test waited out the 5-second timeout of `expect`, and the other
workers reported most of the suite meanwhile: it reported at 74%. For one or two failed
tests, `-n 0` is quicker: `--lf -n 0` took 5.8–5.9 s, `--lf` on 12
workers 7.4–7.5 s, most of it starting twelve worker processes that
each collect the whole suite.

## Running fewer tests: testmon

pytest-testmon records which functions and methods of the suite's code
each test ran, in `.testmondata` (left out of Git). On the next run
with `--testmon` it runs only the tests that ran a function you changed
since.

```bash
uv run pytest --testmon
uv run pytest --testmon --co -q
```

The second command lists the tests it would run, and runs none.

- A change to `ProductPage.add_to_cart` selects the two tests that click
  Add to Cart on the product page. A diff of the test files, as the
  burn-in takes, selects none.
- With nothing changed it runs no test and ends with exit code 0.
- A new major or minor version of a package (not a patch release), a
  package added or removed, or a new Python selects every test.
- It does not see:
  - a file a test reads as text: `tests/test_code_rules.py` reads every
    Python file, and runs none of them;
  - a fixture that runs once per worker: a change to one selects only
    the tests that ran it first (14 of 31 page tests in our run);
  - the shop: a new `SHOPLAB_URL`, or a change in the shop itself,
    selects nothing.
- `-m`, `-k`, `--lf` or a test's node id turn the selection off: it runs every
  test they pick, and only puts the likely failures first.
  `--testmon-forceselect` keeps both.

So testmon is for your own computer, while you work. No selection runs
alone (lesson 2.7.7): run every test before you push, and the pipeline
runs every test on every pull request, as before. The pipeline's
burn-in still takes the changed test files.
