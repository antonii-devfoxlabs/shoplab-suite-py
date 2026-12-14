# ShopLab suite in Python

The test suite of **Automation QA from Zero**, Levels 1 and 2, built again
in Python: Bonus A, "The Same Suite in Python", of the devfoxlabs course. It
tests ShopLab, a small practice shop with a web interface and a REST
API, build 1.0: <https://shoplab-beige.vercel.app>.

It holds the same tests as the TypeScript suite,
[shoplab-suite](https://github.com/antonii-devfoxlabs/shoplab-suite) at
its tag `m10`, and from Part 2 on its tag `l2-m10`: the same ShopLab
pages and flows, the same data, and files with the same jobs. So you
can read the two line by line. The
TypeScript suite runs on Playwright Test; this one runs on pytest, with
the pytest-playwright plugin, and Playwright for Python drives the
browser in both. Every test here passes on ShopLab build 1.0.

## What is here

| Path                                      | What                                                                                                         |
| ----------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| `README.md`                               | This file                                                                                                    |
| `docs/runner-map.md`                      | Each job of Playwright Test, and who does it here (A1.1)                                                     |
| `docs/layers.md`                          | The layers, the package, the fixtures, the API clients, Gherkin, a red (A2.2–6)                              |
| `docs/level-1-checklist.md`               | The whole suite against Level 1's promise (A1.18)                                                            |
| `docs/level-2-checklist.md`               | The whole framework against Level 2's promise (A2.16)                                                        |
| `docs/flakiness.md`                       | Flaky tests: burn-in and a new order (A2.8); reruns and quarantine (A2.9)                                    |
| `docs/speed.md`                           | Speed: durations, distribution modes, a worker group, the last failed first, testmon (A2.10), shards (A2.14) |
| `docs/reports.md`                         | Reports for machines and people: JUnit XML, Allure, the summary, the history (A2.11, A2.12)                  |
| `docs/pipeline.md`                        | What every run is made of: the image, uv, Python and the packages, pinned; a planned upgrade (A2.13)         |
| `docs/two-suites.md`                      | Two suites, one shop: what differs, which tests live where, the rules for both (A2.16)                       |
| `docs/visual.md`                          | Screenshot comparison: the helper, the browser server, the review; the browser matrix (A2.15)                |
| `pyproject.toml`                          | The project: its packages, and the settings of pytest, Ruff and mypy                                         |
| `allurerc.yaml`                           | Allure Report's settings: the results, the one-file report, the history (A2.11)                              |
| `conftest.py`                             | How every run is set up: the suite's plugins, the shop's address, English pages, deadlines                   |
| `uv.lock`                                 | The exact version of every package, written by uv                                                            |
| `.python-version`                         | The Python the suite runs on, a whole version: 3.14.8 (A2.13)                                                |
| `.gitignore`                              | What Git leaves out: `.venv/`, `__pycache__/`, `playwright/.auth/`, `.env`, `test-results/`, `report/`, …    |
| `.github/workflows/tests.yml`             | Runs the suite on every push and pull request, and every night (A1.18), in a pinned image (A2.13)            |
| `.github/workflows/shards.yml`            | Run by hand: the suite over three machines, then one summary and one report (A2.14)                          |
| `.test_durations`                         | How long each test took, stored by `--store-durations`: the shards split by it (A2.14)                       |
| `.env.example`                            | The settings the suite reads, with no values: copy it to `.env`                                              |
| `config/web.env`, `config/services.env`   | Each shop's own settings: its address, and whether it has accounts (A2.5)                                    |
| `tests/conftest.py`                       | Fixtures for every test: API requests, a new customer, the shared customer's sign-in                         |
| `tests/ui/conftest.py`                    | Fixtures for the page tests: the catalogue, the product page, the header, a customer on the page             |
| `tests/ui/test_cart.py`                   | The cart badge, its lines, and a cart that cannot load                                                       |
| `tests/ui/test_header.py`                 | Catalogue in the header leads from the cart to it                                                            |
| `tests/ui/test_catalogue.py`              | The catalogue: search, categories and the Stationery order, pages, cards, a failing shop                     |
| `tests/ui/test_product_page.py`           | The product page: badge, cart line, new tab                                                                  |
| `tests/ui/test_cart_quantity.py`          | The cart quantity: a new quantity, a new line total                                                          |
| `tests/ui/test_account.py`                | Signed-in pages: the account and the orders, as the shared customer, on one worker (A2.10)                   |
| `tests/ui/test_checkout.py`               | The checkout form, per new customer: an order, each empty field (soft)                                       |
| `tests/ui/test_sign_up.py`                | A new customer signs up through the form                                                                     |
| `tests/test_code_rules.py`                | Read the suite's code: no fixed sleep, no pause, no silencing comment, the layers, the CI image (A2.13)      |
| `tests/test_account_pool.py`              | The pool's emails are never the TypeScript suite's (A2.16)                                                   |
| `tests/test_summary.py`                   | The summary's verdicts: a test that passed only on its rerun is flaky (A2.12)                                |
| `tests/api/test_catalogue.py`             | The products API: search, each name a subtest, name order, with no browser                                   |
| `tests/api/test_catalogue_pages.py`       | The products API's pages: five products a page, the page picked by a seed                                    |
| `tests/api/test_sorting.py`               | The products API: a sort by name keeps the same Stationery products (A2.8)                                   |
| `tests/api/test_cart.py`                  | The cart API: add, change, remove; out of stock; its shape                                                   |
| `tests/api/test_orders.py`                | The orders API, and the phone rule at checkout, on the worker's own customer                                 |
| `tests/api/test_cart_files.py`            | The services' files: a shopping list uploaded, a quote downloaded to a temporary folder (A2.7)               |
| `test-data/`                              | Files the tests upload, kept byte for byte as a program saved them (A2.7)                                    |
| `.gitattributes`                          | Keeps `test-data/` byte for byte: Git never changes its line ends (A2.7)                                     |
| `tests/**/__init__.py`                    | Empty: two test files in two folders may share a name                                                        |
| `shoplab_suite/`                          | The framework: every layer under the tests, one package (A2.2)                                               |
| `shoplab_suite/__init__.py`               | Runs first: has pytest explain the failed asserts of the helpers                                             |
| `shoplab_suite/settings.py`               | Every setting, read once from its layers and checked: `settings` (A2.5)                                      |
| `shoplab_suite/show_settings.py`          | Prints the settings a run would use: `uv run python -m shoplab_suite.show_settings` (A2.5)                   |
| `shoplab_suite/api/shop_model.py`         | The models' bases: `ShopModel` for what the shop sends, `ShopRequest` for what the suite sends (A2.4)        |
| `shoplab_suite/api/cart_api.py`           | The cart API's client, `CartApi`, its models and `read_cart` (A2.4)                                          |
| `shoplab_suite/api/orders_api.py`         | The orders API's client, `OrdersApi`; `OrderRequest`, `Order` and their readers (A2.4)                       |
| `shoplab_suite/api/products_api.py`       | The products API's client, `ProductsApi`, and `read_product_list` (A2.4)                                     |
| `shoplab_suite/api/accounts_api.py`       | The accounts API's client, `AccountsApi`: sign up, sign in, sign out; `SignUpDetails` (A2.4)                 |
| `shoplab_suite/api/api_error.py`          | The body of every error of the shop's API, `ApiError`, and `read_error` (A2.4)                               |
| `shoplab_suite/api/expect_status.py`      | The status check, `expect_status`: path, statuses, the shop's reason (A2.6)                                  |
| `shoplab_suite/helpers/cart.py`           | A shared step: put a product in the cart through the API                                                     |
| `shoplab_suite/helpers/catalogue.py`      | Each category a worker has read, kept as a tuple: no test can sort, add or remove (A2.8)                     |
| `shoplab_suite/helpers/account_pool.py`   | The account pool: each worker's accounts by its number, from its worker id (A2.7), and its shard (A2.14)     |
| `shoplab_suite/helpers/seed_pool.py`      | Signs up the pool's missing accounts, through the API (A2.7)                                                 |
| `shoplab_suite/helpers/pdf_text.py`       | The text of a PDF file, with pypdf (A2.7)                                                                    |
| `shoplab_suite/helpers/customers.py`      | The `Customer` type; the worker's own customer or a new one; clean an account; a login file per worker       |
| `shoplab_suite/pages/catalogue_page.py`   | A page object: the catalogue's parts, and what a shopper does there                                          |
| `shoplab_suite/pages/product_page.py`     | A page object: the product page's parts and its Add to Cart                                                  |
| `shoplab_suite/components/site_header.py` | A component object: the header on every page, with the cart badge                                            |
| `shoplab_suite/components/cart_table.py`  | A component object: the cart's table, one row per product                                                    |
| `shoplab_suite/plugins/seed.py`           | The suite's own plugin: `--shoplab-seed`, a line in the header, the `random` fixture, a red's seed (A2.1)    |
| `shoplab_suite/plugins/quarantine.py`     | `--quarantine-check`: every quarantined test names its owner, its issue and a date (A2.9)                    |
| `shoplab_suite/plugins/flaky.py`          | Names each test that passed only on its rerun; `--fail-on-flaky` with workers too (A2.9)                     |
| `shoplab_suite/plugins/evidence.py`       | A failed page test's report shows the page as it was when it failed (A2.11)                                  |
| `scripts/summary.py`                      | The run's Summary page on GitHub, read from the JUnit XML (A2.12), of every shard (A2.14)                    |
| `scripts/browser_server.py`               | Starts the browser server in Docker that draws every screenshot (A2.15)                                      |
| `tests/visual/test_home.py`               | The home page, top to bottom, against its baseline, in the browser server's Chromium (A2.15)                 |
| `tests/visual/conftest.py`                | The `expect_screenshot` fixture: the baselines' folder, the test's folder, `--update-baselines` (A2.15)      |
| `tests/visual/baselines/`                 | The approved screenshots, one per check (A2.15)                                                              |
| `shoplab_suite/helpers/visual.py`         | The screenshot check: Playwright Test's waiting, pixelmatch's count, actual, expected and diff (A2.15)        |
| `shoplab_suite/plugins/visual.py`         | The option `--update-baselines` (A2.15)                                                                      |
| `shoplab_suite/*/__init__.py`             | Empty: make `pages`, `components`, `api`, `helpers` and `plugins` packages inside it                         |

The suite grows lesson by lesson through Part 1 of the bonus, "The
Level 1 Suite in Python". Lesson A1.1 starts it with the map in
`docs/`. Lesson A1.2 adds the Python project and the first run.
Lesson A1.3 translates the header test. Lesson A1.4 adds the
commands that run and read it to the map. Lesson A1.5 translates the
search tests, and their checks. Lesson A1.6 translates the rest of the
catalogue tests that need no network route, with their locators and
actions. Lesson A1.7 adds `conftest.py`, where the suite changes a
fixture of the plugin so that every page opens in English. Lesson A1.8
gives every step, every check and every test a deadline. Lesson A1.9
translates the tests that wait for a response or a new tab, and the
tests that answer the page's requests with network routes. Lesson
A1.10 translates the API tests, with a request fixture of the suite's
own and a Pydantic model of the cart's shape, and the cart test that
puts its products in through the API. Lesson A1.11 groups the tests in
classes, marks each with its story, and translates the orders tests,
with a new customer per test and one test case per phone number.
Lesson A1.12 signs up one shared customer once per run, saves the
signed-in state to `playwright/.auth/`, and translates the tests that
start from it, the checkout tests and the sign-up test. Lesson A1.13
fills pytest's table in `pyproject.toml`: where the tests are, strict
mode, the options of every run, the shop to test and the device. It
reads settings from the environment and from `.env`, and signs in to an
account that already exists when the settings name one. Lesson A1.14
moves what the page tests know about a page into page objects and
component objects, hands them to the tests through fixtures in
`tests/ui/conftest.py`, translates the cart quantity tests, and has
pytest explain a failed assert inside a helper. Lesson A1.15 has
Ruff and mypy read the code before the tests run, with the settings in
`pyproject.toml`, and gives the TypeScript suite's other lint rules a
home in `tests/test_code_rules.py`. Lesson A1.16 has every failed test
keep a screenshot and a trace in `test-results/`, has the cart helper put
the shop's answer in its failure, and adds pytest-repeat, which runs a
test many times in a row. Lesson A1.17 adds pytest-xdist, which runs
the tests on several workers at once, and gives each worker a login
file of its own. Lesson A1.18 runs the suite on GitHub on every push,
every pull request and every night: the smoke tests first, then the
four checks. It keeps an HTML report and the evidence of every run, and
skips the tests that sign up a customer there. It also adds
`docs/level-1-checklist.md`, the level's checklist with pytest's
evidence, and Part 1 ends.

Part 2 of the bonus, "The Level 2 Framework in Python", grows the suite
into the framework of the TypeScript suite at its tag `l2-m10`. Lesson
A2.1 adds the suite's first plugin of its own, `plugins/seed.py`: an
option, `--shoplab-seed`, a line in the header of every run, the
`random` fixture, and the seed of a red in its report. It translates
the catalogue's pages test, whose page comes from that fixture.
Lesson A2.2 gives the suite the framework's layout: every layer under
the tests moves into one package, `shoplab_suite`, and the fixtures
into a `conftest.py` per folder of tests. The customer fixture, written
twice before, is written once in `tests/conftest.py`, and
`tests/ui/conftest.py` swaps in the page's own request for it. A test
in `tests/test_code_rules.py` checks the layer rule, and
`docs/layers.md` maps the layers. Lesson A2.3 tries Gherkin with
pytest-bdd on the branch `bdd-prototype`, and `docs/layers.md` says why
the suite does not use it. Lesson A2.4 gives the suite its API layer:
a client for each part of the shop's API in `shoplab_suite/api/`,
Pydantic models for what the suite sends and reads, and the layer rule
for the clients. Lesson A2.5 reads every setting once, in
`shoplab_suite/settings.py`, with pydantic-settings: one file of
settings for each shop in `config/`, and `SHOPLAB_ENV=services` to test
the services.
Lesson A2.6 makes every red explain itself: one status check,
`expect_status`, quotes the shop's reason; the checkout form's three
checks are soft; and the search test checks each name in a subtest.
Lesson A2.7 shares data across the workers. An account pool gives each
worker accounts of its own, picked by its worker id; the run signs up
the missing ones once, under a file lock, before any test signs in.
It translates the services' file tests: a shopping list uploaded, and
a quote saved in the test's own temporary folder.
Lesson A2.8 hunts flaky tests. The pipeline's `burn-in` job runs every
test file a pull request changes ten times, with pytest-repeat, and
pytest-randomly takes the tests in a new order on every run. It
translates the sorting test and the Stationery order test, on a list
each worker keeps as a tuple. The branch `kofi-catalogue` holds the same
two tests before their repair, for the lesson.

Lesson A2.9 keeps flaky tests from hiding. The pipeline's test job
runs a failed test once more, with pytest-rerunfailures, and
`--fail-on-flaky` keeps the run red when only the rerun passed; the
suite's plugin `plugins/flaky.py` keeps that promise with workers too.
A test that cannot be repaired today goes into quarantine with the
marker `quarantine(owner, issue, until)`: `plugins/quarantine.py`
checks every one, and the pipeline's `quarantine` job runs them apart,
out of the run's verdict. The branch `catalogue-pages` holds a flaky
catalogue pages test, for the lesson.

Lesson A2.10 makes the suite faster to work with. `--durations` shows
where the time goes. Every run hands the tests out with
`--dist loadgroup`, which keeps the account tests on one worker, so the
shared customer signs in once. `--ff` runs the last failures first, and
pytest-testmon runs only the tests that ran the code you changed, on
your own computer. `docs/speed.md` holds the numbers and the limits.

Lesson A2.11 gives the suite reports for machines and for people.
pytest writes JUnit XML. Allure takes the place of pytest-html: the
helpers name their steps, the seed and a failed page are attached, and
each report shows every test's last runs. `docs/reports.md` says why
Allure, and what it costs.

Lesson A2.12 writes the reports in the pipeline. `scripts/summary.py`
turns the JUnit XML into the run's Summary page, and each Allure report
reads the history of `main`, kept on the branch `history`.

Lesson A2.13 gives every run the same tools. The pipeline runs in
Microsoft's image for the locked Playwright, pinned by its digest; uv
has a version of its own, and `.python-version` names a whole Python.
`tests/test_code_rules.py` goes red when `uv.lock` and the image name
two Playwright versions. `docs/pipeline.md` holds every pin and the
way to upgrade them.

Lesson A2.14 splits the suite over machines. pytest-split hands each
shard a third of the time stored in `.test_durations`, all shards cut
one list by one seed, and each shard's accounts carry its number.
`.github/workflows/shards.yml` runs three shards by hand, then joins
their results into one summary and one Allure report. `docs/speed.md`
holds the numbers, and why every push still runs on one machine.

Lesson A2.15 gives the suite what Playwright Test has and Python does
not. A helper compares a screenshot with its baseline, with pixelmatch
and Playwright Test's waiting, and `--update-baselines` writes it
again; the browser server of `scripts/browser_server.py` draws every
picture, and the pipeline's `visual` job runs the visual tests. The
`browsers` job runs the UI tests in Firefox, WebKit and an emulated
phone, one pytest run each. `docs/visual.md` holds the review, and
`docs/runner-map.md` what stands in for projects, UI mode, component
tests and merged reports.

Lesson A2.16 runs both suites against one shop. The pool's emails carry
`py`, so the two suites never sign in to one account, and
`docs/two-suites.md` says what really differs, which tests live where,
and the rules for living with both. Its project step adds
`docs/level-2-checklist.md`, the level's checklist with this suite's
evidence, and Part 2 ends.

## Run it

You need [uv](https://docs.astral.sh/uv/getting-started/installation/).
It installs Python 3.14.8, the version in `.python-version`, and the
packages by itself. The first command downloads the Chromium made for
the Playwright version in `uv.lock`. The pipeline runs the same Python
and packages in Microsoft's image for that version (`docs/pipeline.md`).

```bash
uv run playwright install chromium
uv run pytest
```

On Linux, the first command is
`uv run playwright install --with-deps chromium`.

Before you ask anyone to review a change, run the checks that read the
code, in this order. Each one must pass before the next:

```bash
uv run ruff check
uv run ruff format --check
uv run mypy .
uv run pytest
```

`uv run ruff check` runs the linter, and `uv run ruff format` lays every
file out the one way `pyproject.toml` sets. `uv run mypy .` checks the
types. The last command runs the tests, and with them
`tests/test_code_rules.py`, which refuses a fixed sleep, a
`page.pause()` and a comment that silences Ruff or mypy.

Every run shares the tests out to workers, one per logical core of
your computer (`-n auto` in `pyproject.toml`). To run without workers,
for example to see what a test prints with `-s` or which fixtures run
with `--setup-show`, add `-n 0`.

To see where the time goes, add `--durations=5`: the five slowest
phases of the run. While you work on a change,
`uv run pytest --testmon` runs only the tests that ran the lines you
changed; run every test before you push (`docs/speed.md`).

To run one shard of three, as one machine of `shards.yml` does, add
`--splits 3 --group 1` and one seed for every shard, for example
`--randomly-seed=7`. After you add tests, `--store-durations` writes
`.test_durations` again (`docs/speed.md`).

The visual tests compare screenshots drawn by one browser, the browser
server's. Start it in a second terminal with
`uv run python scripts/browser_server.py` (it needs Docker), and put
`SHOPLAB_BROWSER_SERVER=ws://127.0.0.1:3000/` before the command:
`SHOPLAB_BROWSER_SERVER=ws://127.0.0.1:3000/ uv run pytest tests/visual`.
Without it they are skipped. After a change you meant, review the diff,
then add `--update-baselines` (`docs/visual.md`). To run the UI tests
in another engine, name its browser and its device:
`uv run pytest tests/ui --browser firefox --device "Desktop Firefox"`.

A failed test leaves a screenshot of its last page and a trace in
`test-results/`, in a folder named after the test. Every run empties
that folder first. Open a trace with
`uv run playwright show-trace <path to trace.zip>`.

Every run also writes two records to `report/`: JUnit XML for
machines, and Allure's results for people. To see the report, run
`npx --yes allure@3.34.1 generate --clean` (it needs Node.js) and double-click
`report/allure/index.html`: every test with its verdict, and for a
failed test its error, its steps, its seed and the page as it was
(`docs/reports.md`).

GitHub runs the same four checks on every push to the main branch and
to every pull request, as `.github/workflows/tests.yml` says, with the
smoke tests (`uv run pytest -m smoke`) first. There a failed test runs
once more, and a test that passed only on its rerun still fails the
run; quarantined tests run in their own job (`docs/flakiness.md`). It writes
the run's Summary page, and keeps the Allure report and `test-results/`
as one artifact, `allure-report`, for 30 days. After a push and every
night, it adds the run to the history on the branch `history`. There
it skips the tests that sign up a customer, unless the repository's
variable `SHOPLAB_ALLOW_SIGN_UP` is `yes`.

Once in a while, and before you call the suite done, read the whole
suite against `docs/level-1-checklist.md` (lesson A1.18), then against
`docs/level-2-checklist.md` (lesson A2.16).

Every run takes the tests in a new random order (pytest-randomly), and
the header names its seed: `Using --randomly-seed=<seed>`. To take the
same order again, give it back with no workers:
`uv run pytest -n 0 --randomly-seed=<seed>`. `-p no:randomly` runs the
files in their own order. `docs/flakiness.md` says why it needs `-n 0`.

A test that takes the `random` fixture gets a new seed on every run.
When it fails, its report ends with a section, `shoplab-seed`, that
names the seed. Give it back to make the same numbers again, for
example `uv run pytest tests/api/test_catalogue_pages.py
--shoplab-seed=222941531`. `uv run pytest --help` lists the option.

The suite tests build 1.0 on the web. To test the services on your
computer, put `SHOPLAB_ENV=services` before the command. To test
another copy of the shop, or to sign in to an account that already
exists, copy `.env.example` to `.env` and fill in what you need.
`uv run python -m shoplab_suite.show_settings` prints the settings a
run would use, after every layer.

## Tags

| Tag        | The suite at                                           |
| ---------- | ------------------------------------------------------ |
| `a1-start` | The start of Bonus A: this README and the map, no code |
| `a1`       | The end of Part 1, The Level 1 Suite in Python         |
| `a2-l1`    | Lesson A2.1: the suite's own plugin, `plugins/seed.py` |
| `a2-l2`    | Lesson A2.2: one package, a `conftest.py` per folder   |
| `a2-l3`    | Lesson A2.3: why the suite does not use Gherkin        |
| `a2-l4`    | Lesson A2.4: the API clients and their models          |
| `a2-l5`    | Lesson A2.5: the settings, read once and checked       |
| `a2-l6`    | Lesson A2.6: reds that explain themselves              |
| `a2-l7`    | Lesson A2.7: an account pool, seeded once, and files   |
| `a2-l8`    | Lesson A2.8: a burn-in job, and a new order every run  |
| `a2-l9`    | Lesson A2.9: reruns that hide nothing, and quarantine  |
| `a2-l10`   | Lesson A2.10: durations, a worker group, testmon       |
| `a2-l11`   | Lesson A2.11: JUnit XML, Allure, steps and attachments |
| `a2-l12`   | Lesson A2.12: the summary and the history on GitHub    |
| `a2-l13`   | Lesson A2.13: a pinned image, uv and Python            |
| `a2-l14`   | Lesson A2.14: shards by duration, one joined report    |
| `a2-l15`   | Lesson A2.15: screenshots, the browser matrix          |
| `a2-l16`   | Lesson A2.16: two suites, one shop; Level 2 checklist  |
| `a2`       | The end of Part 2, The Level 2 Framework in Python     |

## Use invented data only

ShopLab is a practice shop that other learners use too. Its data is
readable by them. Use invented names and `@example.com` addresses,
never your own.
