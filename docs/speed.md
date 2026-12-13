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

## Shards: pytest-split

The TypeScript suite splits a run into three shards with
`--shard=1/3`, by count: each machine gets a third of the tests
(lesson 2.7.3). pytest has no shards of its own. pytest-split adds
them, and splits by time instead, from the durations stored in
`.test_durations`.

```bash
uv run pytest --splits 3 --group 1 --randomly-seed=7
uv run pytest --store-durations
```

The first command runs the first of three shards. The second runs
every test and writes how long each one took into `.test_durations`.
The file goes into Git, so every machine splits by the same numbers.

- Every shard must cut the same list, or some tests run twice and
  others never. pytest-randomly shuffles the tests before pytest-split
  cuts them, and each shard picks a seed of its own. pytest-split's
  default algorithm, `duration_based_chunks`, cuts the shuffled order
  into runs of tests that follow each other. So each shard cut a
  different list: in two of our runs, all three shards were green, and
  only 55 of the 63 tests had run.
- `--splitting-algorithm least_duration` in `pyproject.toml` sorts the
  tests by name before it hands them out, the longest first, each to
  the shard with the least time so far. The shuffle no longer matters:
  every shard cuts the same list, whatever its seed. It gave shards of
  20, 21 and 22 tests, about 33.4 s each by the stored durations.
- Every shard still gets one seed, the run's number:
  `--randomly-seed=${{ github.run_id }}` in
  `.github/workflows/shards.yml`. Then a red shard runs again on your
  computer in the same order, with `--splits 3 --group 2` and that
  seed.
- A test missing from `.test_durations` counts as the average of the
  others. Store the durations again when you add tests, or when the
  shards drift apart in time; the run still runs every test.
- Each shard's workers are numbered from `gw0` again, so a shard puts
  its number into the names of its pool's accounts:
  `shard-2.worker-0.customer`. Without it, two machines sign in to
  one customer at the same time (`shoplab_suite/helpers/account_pool.py`).
- Each shard writes its own JUnit XML. `scripts/summary.py` takes them
  all and tells them as one run; its time is the slowest shard's. The
  join job of `shards.yml` builds one Allure report from every shard's
  results.

Three runs of each, seed 7, every shard on its own on this computer,
the time pytest prints at the end:

| Split                | Shard 1     | Shard 2     | Shard 3     |
| -------------------- | ----------- | ----------- | ----------- |
| By count, as TS does | 5.19–6.27 s | 8.19–9.25 s | 2.97–3.35 s |
| By the durations     | 6.14–6.79 s | 5.03–5.91 s | 4.75–5.30 s |

The whole suite, in one run with no shards, took 8.98–12.71 s.

By count, the second shard got 21 browser tests, the first 9 and the
third 1, so the second ran longest. A sharded run ends when its slowest shard ends: 8 to 9 s by
count, 6 to 7 s by the durations. "By count" here is
`--splitting-algorithm=duration_based_chunks` with an empty durations
file, `{}`: pytest-split then gives every shard the same number of
tests, as `--shard` does.

Each shard ran alone, with all 12 cores of this computer. A GitHub
runner usually has fewer, so there every shard takes longer; the
slowest shard still sets the end.

`shards.yml` runs only when you start it by hand: the Actions tab,
Tests in shards, Run workflow. The pipeline of every push stays on one
machine. In the run of 13 December 2026 (49170800396), getting ready
took about 35 s and the tests about 10 s ("38 passed, 25 skipped in
9.54s"). Three machines would each pay the getting ready again: three
times the machine time, to save a few seconds of tests. GitHub's
machines change, so these times may too.
