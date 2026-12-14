# The Level 2 checklist, for the Python suite

The whole framework, read against what Level 2 of the course promises:
the nine lines of shoplab-suite's `docs/level-2-checklist.md` (lesson
2.10.8), with the evidence pytest, Ruff, mypy and GitHub give for this
suite. Read it at the end of Part 2 of Bonus A, and whenever you change
the suite a lot. `docs/level-1-checklist.md` still holds, and comes
first.

Every line has its evidence, and the evidence can say no: break the
line once, and watch it change. The evidence is a **command** you run
today, a **record** (a run, the branch `history`, an issue with an
owner and a date, a decision or a map in `docs/`), or a **setting** on
GitHub, read on its own page.

Some promises are about the shop, not the suite. Their record is kept
once, for both suites, and this file points to it
(`docs/two-suites.md`, rule 4).

## 1. Level 1's checklist still holds

- [ ] Every line of `docs/level-1-checklist.md` passes, with its own
      evidence.
- [ ] The tests this computer skips run somewhere: the `visual` job
      runs the visual test, and the four tests of
      `tests/api/test_cart_files.py` pass with `SHOPLAB_ENV=services`
      against the services on your computer. Every other skipped test
      is a question.

## 2. Each risk is tested at the cheapest level that can catch it

- [ ] Kept once, for both suites: in `shoplab-services`, every risk of
      `docs/risk-register.md` has a row in `docs/test-map.md`.

## 3. One architecture, and only the patterns that pay

- [ ] `uv run ruff check` passes, and so do the layer rules of
      `tests/test_code_rules.py`: page objects and API clients import
      nothing from the layers above them.
- [ ] `docs/layers.md` maps the layers. The decisions behind them are
      shoplab-suite's `docs/decisions/`, kept once for both suites, and
      `docs/two-suites.md` says where this suite differs.

## 4. Every test has its own data, in parallel

- [ ] With an account pool, `uv run pytest --count=2` passes: each
      worker signs in to accounts of its own, and each test makes the
      data it checks.

## 5. Nothing is left to chance

- [ ] Every run takes the tests in a new order: the header says
      `Using --randomly-seed=…`, and the run is green.
- [ ] `TZ=Pacific/Kiritimati uv run pytest` passes.

## 6. The flake rate stays near zero

- [ ] `uv run pytest --quarantine-check` passes.
- [ ] `uv run pytest --count=10`: no test fails on this computer.
- [ ] Every red of `main` since the last review has its record: the
      commit that repaired it, or an open issue with an owner and a
      date that has not passed. Read them on the **Actions** tab.

## 7. Feedback stays inside its time budget

- [ ] One team, one budget: the last run of `main` fits the ten
      minutes of shoplab-suite's `docs/speed.md`. Read **Total
      duration** on its page. A pull request's run has the same jobs.

## 8. The team owns the pipeline

- [ ] On GitHub, **Settings**, then **Rulesets**: a ruleset on the
      default branch requires the `test` and `visual` checks.
- [ ] The branch `history` has a night run from the last two days.
- [ ] A pull request's run has the jobs `test` and `visual`. The load,
      security and accessibility checks test the shop, not a suite:
      shoplab-suite runs them, once, for both.

## 9. Its tools were chosen on evidence

- [ ] `docs/two-suites.md` says what differs, which suite the team
      keeps, and when to ask again. The eight questions and their
      weights are shoplab-suite's `docs/tool-choice.md`, kept once.
- [ ] Every package of `pyproject.toml` passes the licence and lifetime
      gates of `docs/tool-choice.md`, read on its page on
      <https://pypi.org>, or has an issue with its owner and its exit.
