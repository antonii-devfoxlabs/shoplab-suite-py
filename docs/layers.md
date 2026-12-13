# The suite's layers

The code the tests stand on is sorted into the same six layers as the
TypeScript suite's (its `docs/layers.md`, lesson 2.2.1). A layer may use
the layers below it, and never one above it, so a change in the shop is
made in one layer only. This file says where each layer lives in
Python (lesson A2.2).

| Layer               | Its job                                            | Here                                                      |
| ------------------- | -------------------------------------------------- | --------------------------------------------------------- |
| Tests               | What is checked, in the shop's words               | `tests/`, and the `conftest.py` files under it            |
| Domain              | The shop's words: customers, orders, products      | Not yet: the values are in the tests and the helpers      |
| Page and API client | How to reach the shop: its pages, its API          | `shoplab_suite/pages/`, `components/`, `api/`             |
| Core                | What every test runs on: runner, browser, requests | pytest, pytest-playwright, `shoplab_suite/plugins/`       |
| Configuration       | Where and how: the shop's address, time limits     | `pyproject.toml`, `conftest.py`, `settings.py`, `config/` |
| Reporting           | What a run tells people: reports, traces           | Allure, JUnit XML, `scripts/summary.py` (`docs/reports.md`) |

`shoplab_suite/helpers/` holds single steps that tests and fixtures
share, such as putting a product in the cart through the API. They
send their requests through the API clients.

## One package for the framework

Every layer under the tests is one package, `shoplab_suite`. Python
finds an import by its first name, so each folder at the top of the
suite would be one more top-level name, beside every package
installed. One package is one name, and every import of the framework
says where it comes from: `from shoplab_suite.pages.catalogue_page
import CataloguePage`.

- **Code that a test imports lives in the package**, types included:
  `Customer` is in `shoplab_suite/helpers/customers.py`. Nothing
  imports a `conftest.py`.
- **`shoplab_suite/__init__.py` runs first**, before any module of the
  package, so it is where pytest is asked to explain the asserts of
  the helpers.

## How the fixtures are built

The `conftest.py` files are where the suite builds its parts and joins
them up, its composition root. No other code makes a customer or opens
a page for a test:

- **The root `conftest.py` sets up the run**, as `playwright.config.ts`
  does: the suite's plugins, the shop's address from the settings, the
  browser's language and the deadlines.
- **`tests/conftest.py` builds what every test may ask for**:
  `api_request`, `customer_request`, `customer`, `shared_customer`.
- **`tests/ui/conftest.py` builds the page parts**, and gives
  `customer_request` again, as the page's own request. A fixture in a
  folder's `conftest.py` wins over one of the same name higher up, for
  the tests in that folder. So a page test's customer signs up on the
  page, and an API test's needs no browser.
- **One fixture of a name in each file.** Ruff refuses a second one in
  the same file (F811).
- **A test file may add a part of its own**, as
  `tests/ui/test_checkout.py` adds `cart`.

## The settings

Every setting the suite reads is read once, checked, and handed to the
rest of the code as one typed object, `settings` from
`shoplab_suite/settings.py`, as `config/settings.ts` does in the
TypeScript suite (lessons 2.3.7 and A2.5).

- **One list.** The class `Settings` names every setting and what it
  may hold, with pydantic-settings. A value that does not fit, or a
  name it does not know, stops the run before any test starts, with
  the setting's name in the message.
- **Layers, and the later one wins.** The environment's file,
  `config/web.env` or `config/services.env` (in Git, no secrets), then
  your `.env` (not in Git), then the terminal, for one run.
  `SHOPLAB_ENV` picks the environment: `web` unless you say otherwise.
- **A misspelt name stops the run in every layer.** pydantic-settings
  refuses one in a file. From the terminal it reads only the names it
  knows, so `settings.py` itself refuses any other `SHOPLAB_` name.
- **A shop's settings live in its environment's file.** `.env` holds
  what is yours: which environment you work on, and your account.
- **Nothing else reads `os.environ`.** Ruff refuses it anywhere but
  `shoplab_suite/settings.py` (TID251). Code that needs a setting
  imports `settings`.
- **The shop's address comes from the settings only.** The root
  `conftest.py` gives `base_url` from `settings.url`, and stops a run
  that names the shop with pytest-playwright's `--base-url` or
  `PYTEST_BASE_URL`.
- **`uv run python -m shoplab_suite.show_settings` prints what a run
  would use**, after every layer, with the password as stars.

## The layer rule, checked

`tests/test_code_rules.py` reads the imports of `shoplab_suite/pages/`,
`shoplab_suite/components/` and `shoplab_suite/api/`, and fails when
one of them imports from `tests`, a `conftest.py` or
`shoplab_suite.helpers`. The suite's
plugin is in the core, below them, so the rule leaves it out. Ruff's TID252 refuses a relative import that
climbs a folder, so each import names its layer in full.

## How the API clients are written

The same choices as the TypeScript suite's `docs/layers.md` (lessons
2.2.9 and 2.2.10), in Python (lesson A2.4):

- **One part of the API each.** A client knows the paths of one part
  of the API: `shoplab_suite/api/cart_api.py` the cart's. A test that
  uses two parts uses two clients.
- **Responses out, statuses in the test.** A method sends one request
  and hands back the response. The test checks the status, because a
  status is often what an API test is about.
- **Every response is read through a model.** `read_cart` checks the
  response's shape at run time, with `model_validate_json`, then hands
  the test a typed `Cart`. A field that is missing or of another type
  stops the test there, and the message names the field.
- **A model names the fields the suite reads.** A field the shop adds
  is left out (`ShopModel`). The model is the type too, so the two
  never disagree.
- **What the suite sends is a model the suite owns** (`ShopRequest`).
  mypy checks the code that builds it: a name the model does not have
  is an error before any run. `model_dump(by_alias=True)` writes the
  body in the shop's camelCase. It holds types, never the shop's
  rules: a test must be able to send a request the shop refuses.
- **Every request goes through a client.** The accounts, cart, orders
  and products APIs each have one, so no test or helper writes a path
  of the API itself.

## What a red tells a stranger

A red is read by someone who did not write the code: a teammate, the
services team, you in six months. pytest already shows where it failed:
the test's line, and each helper on the way (lesson A1.4). The rest
must be in the red itself (lessons 2.3.8 and A2.6):

- **What, and why: `expect_status`.** Every status check is
  `expect_status(response, 201)`, from
  `shoplab_suite/api/expect_status.py`, the twin of `toHaveStatus`.
  When it fails, it names the path, both statuses and the shop's own
  reason (`Your cart is empty (empty_cart)`), with each field it
  refused. `__tracebackhide__` leaves the helper out of the red, so the
  red points at the line that called it.
- **A check never fails on its own.** `expect_status` reads the body
  only to quote it; a response that is not the shop's error, such as a
  404 page, still reports its status.
- **Every failure at once, where they do not depend on each other.**
  The last checks of a test, each reading one fact of the result, may
  be soft: `expect.soft(...)` for a page, a locator or a response, and
  a subtest, `subtests.test(...)`, for any other value, such as each
  name in a list. A soft check's red names no line, so each one carries
  a message. A check that a later line needs stays hard.
- **A message says why; it never hides what.** `assert x, "why"` keeps
  pytest's values under the message. `expect(x, "why")` takes the place
  of Playwright's first line, so use it where that line adds nothing.
- **Steps and attachments come from Allure.** pytest has neither on its
  own. A helper names its step with `with allure.step("…"):`, in the
  shop's words, and `allure.attach` puts data on the test's page in the
  report (lesson A2.11, `docs/reports.md`).

## Data across workers

Every worker is a process of its own, and the shop is one for all of
them (lessons 2.4.3, 2.7.2 and A2.7). What two workers could both
change is given to each worker apart, and what must happen once per run
happens under a lock:

- **An account per worker.** With `SHOPLAB_ACCOUNT_POOL` and its
  password set, a test's `customer` is its worker's own account,
  `<pool>.worker-<n>.<role>@example.com`. The number comes from the
  worker id: `gw3` is 3, and a run with no workers, `master`, is 0.
  Without a pool, each test signs up a new invented customer.
- **Clean before, not after.** The `customer` fixture places what an
  earlier test left in the cart and cancels every open order before the
  test starts (lesson 2.4.4). No test removes a line from a pooled
  account's cart: the next test's fixture cleans it.
- **Once per run, under a lock.** pytest has no setup project, and
  every worker runs a session fixture. The autouse `account_pool`
  fixture in `tests/conftest.py` takes a `FileLock` in the folder all
  the run's workers share, the parent of each worker's temporary
  folder. The first worker seeds the pool and leaves a mark; the others
  wait, find the mark, and go on.
- **A file a test saves goes to its own `tmp_path`.** pytest makes a
  new folder for each test, inside its worker's folder, and keeps the
  last three runs. Never a fixed path, and never `test-results/`, which
  pytest-playwright empties at each worker's first test.

## Gherkin: tried on a branch, not used here

Lesson A2.3 tried Gherkin with pytest-bdd on the branch
`bdd-prototype`, as lesson 2.2.7 did in the TypeScript suite with
playwright-bdd. The order cancel test became a scenario in
`features/orders.feature`, and its steps ran on the suite's own
fixtures. It stays on that branch, for the reason the TypeScript
suite's `docs/layers.md` gives:

- Everyone who writes or changes the tests writes code. The product
  owner agrees a story's examples with the team before it is built.
  That talk is where the value is. Nobody else writes or reviews the
  scenario files.
- pytest-bdd needs no command to generate the tests. It still adds a
  second file for each test's words, steps whose keyword and words
  must match that file exactly, and one more dependency. A missing
  step is found only when its test runs. A failed check points at the
  step's code, not at the line of the scenario.

The agreed examples become tests whose names use the shop's words,
marked with their story (`sl8`). Look at Gherkin again when people
who do not write code write or review the scenarios of every story.
