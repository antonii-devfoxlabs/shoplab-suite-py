# Two suites, one shop

ShopLab now has two suites: `shoplab-suite` in TypeScript and this one
in Python. This file says what really differs between them, which tests
live where, and the rules that let both test one shop without getting
in each other's way (lesson A2.16).

## What is the same

- **The library.** Playwright 1.65 drives the browser in both: the same
  locators, the same `expect`, the same traces.
- **The shop and the tests.** The same pages and flows of build 1.0,
  the same invented data, the same story markers (`@SL-4` there, `sl4`
  here).
- **The design.** Page clients and components, API clients with typed
  models, fixtures, one settings module, an account pool per worker.
  `docs/runner-map.md` maps every file of one suite to the other.

## What really differs

| Part                     | shoplab-suite                    | shoplab-suite-py                          |
| ------------------------ | -------------------------------- | ----------------------------------------- |
| The runner               | Playwright Test, one package     | pytest and nine plugins                   |
| Waiting for the browser  | `await` on every call            | The sync API: no `await`                  |
| Types                    | TypeScript                       | Type hints, checked by mypy               |
| The shape of a response  | zod                              | Pydantic                                  |
| Code checks              | oxlint, Prettier, `tsc`          | Ruff, its formatter, mypy                 |
| What the runner lacks    | Nothing here                     | Five things (runner map, last section)    |
| Tests on build 1.0       | 121: 98 passed, 23 skipped       | 67: 62 passed, 5 skipped                  |

Counted on 14 December 2026, against a local build 1.0 with an account
pool. Both runs took about 7 to 12 seconds on the course's computer.
The time says how many tests ran and how many workers ran them, not
which language is faster: both wait for the same shop and the same
browser.

## Which tests live where

- **In both:** the Level 1 tests, and the tests of the framework that
  Part 2 of the bonus translated.
- **Only in shoplab-suite:** 21 test files that Part 2 did not
  translate. Accessibility and page performance; who may touch an
  order; GraphQL, gRPC, the order events and rows; the shop's settings,
  delivery names, the free delivery line, two carts changed at once,
  the Garden products, email and sign-in codes; healing, the journey,
  the home page, the phone width and the account page's screenshot.
  Part 2 translated the framework, not every test.
- **Only here:** the tests of the suite's own code:
  `tests/test_code_rules.py`, `tests/test_summary.py` and
  `tests/test_account_pool.py`.

## Rules for living with both

1. **Each suite has its own accounts.** Every pool email of this suite
   carries `py` after the pool's name
   (`shoplab_suite/helpers/account_pool.py`), so the two suites never
   sign in to one account, even with the same `SHOPLAB_ACCOUNT_POOL`.
   An account you name in `SHOPLAB_CUSTOMER_EMAIL` is one per suite
   too.
2. **One Playwright version for both.** A browser server serves only a
   client with the same first two numbers. Upgrade both suites in the
   same week, and the server image with them (`docs/pipeline.md`, "A
   planned upgrade").
3. **A new test goes into one suite.** Into both only while a parity
   check needs it, as `docs/migration.md` of shoplab-suite did.
4. **What describes the shop is kept once.** The bug report guide
   (shoplab-suite's `docs/bug-report.md`), the risk register and the
   test map (shoplab-services), and the visual baseline, which one
   browser server drew byte for byte the same for both.
5. **A red in one suite, run its twin.** Before you report a bug in the
   shop, run the same test in the other suite. Red in both: look at the
   shop. Red in one: look at that suite first.

## Which one to keep

For ShopLab, the eight questions of shoplab-suite's
`docs/tool-choice.md` answer it. The library is the same, so Product,
Debugging and Speed do not tell the suites apart. Team and Language do:
the shop and its services are TypeScript, and the four testers write it
every day. So shoplab-suite stays the team's suite, and this one is
the course's second copy of it.

The answer flips where those two answers flip: a shop written in
Python, a team that reads Python every day, or tests that need
Python's own libraries. Ask the eight questions again when the team or
the product changes.
