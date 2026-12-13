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

| Path                                                                 | What                                                                                                                             |
| -------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| `README.md`                                                          | This file                                                                                                                        |
| `docs/runner-map.md`                                                 | Each job of Playwright Test, and who does it here (A1.1)                                                                         |
| `docs/level-1-checklist.md`                                          | The whole suite against Level 1's promise (A1.18)                                                                                |
| `pyproject.toml`                                                     | The project: its packages, and the settings of pytest, Ruff and mypy                                                             |
| `conftest.py`                                                        | For every test: the suite's plugins, settings from `.env`, English pages, deadlines, API requests, the shared customer's sign-in |
| `uv.lock`                                                            | The exact version of every package, written by uv                                                                                |
| `.python-version`                                                    | The Python the suite runs on: 3.14                                                                                               |
| `.gitignore`                                                         | What Git leaves out: `.venv/`, `__pycache__/`, `playwright/.auth/`, `.env`, `test-results/`, `report/`                           |
| `.github/workflows/tests.yml`                                        | Runs the suite on GitHub on every push and pull request, and every night (A1.18)                                                 |
| `.env.example`                                                       | The settings the suite reads, with no values: copy it to `.env`                                                                  |
| `tests/ui/test_cart.py`                                              | The cart badge, its lines, and a cart that cannot load                                                                           |
| `tests/ui/test_header.py`                                            | Catalogue in the header leads from the cart to it                                                                                |
| `tests/ui/test_catalogue.py`                                         | The catalogue: search, categories, pages, cards, a failing shop                                                                  |
| `tests/ui/test_product_page.py`                                      | The product page: badge, cart line, new tab                                                                                      |
| `tests/ui/test_cart_quantity.py`                                     | The cart quantity: a new quantity, a new line total                                                                              |
| `tests/ui/conftest.py`                                               | Fixtures for the page tests: the catalogue, the product page, the header                                                         |
| `tests/ui/test_account.py`                                           | Signed-in pages: the account and the orders, as the shared customer                                                              |
| `tests/ui/test_checkout.py`                                          | The checkout form, per new customer: an order, each empty field                                                                  |
| `tests/ui/test_sign_up.py`                                           | A new customer signs up through the form                                                                                         |
| `tests/test_code_rules.py`                                           | Read the suite's code: no fixed sleep, no pause, no comment that silences a check                                                |
| `tests/api/test_catalogue.py`                                        | The products API: search, with no browser                                                                                        |
| `tests/api/test_catalogue_pages.py`                                  | The products API's pages: five products a page, the page picked by a seed                                                        |
| `tests/api/test_cart.py`                                             | The cart API: add, change, remove; out of stock; its shape                                                                       |
| `tests/api/test_orders.py`                                           | The orders API, and the phone rule at checkout, per new customer                                                                 |
| `helpers/cart.py`                                                    | A shared step: put a product in the cart through the API                                                                         |
| `helpers/customers.py`                                               | New invented customers, unique emails; cancel orders; a login file per worker                                                    |
| `pages/catalogue_page.py`                                            | A page object: the catalogue's parts, and what a shopper does there                                                              |
| `pages/product_page.py`                                              | A page object: the product page's parts and its Add to Cart                                                                      |
| `components/site_header.py`                                          | A component object: the header on every page, with the cart badge                                                                |
| `components/cart_table.py`                                           | A component object: the cart's table, one row per product                                                                        |
| `plugins/seed.py`                                                    | The suite's own plugin: `--shoplab-seed`, a line in the header, the `random` fixture, a red's seed (A2.1)                        |
| `tests/**/__init__.py`                                               | Empty: two test files in two folders may share a name                                                                            |
| `pages/__init__.py`, `components/__init__.py`, `plugins/__init__.py` | Empty: make `pages`, `components` and `plugins` packages the suite imports from                                                  |
| `helpers/__init__.py`                                                | Makes `helpers` a package, and has pytest explain its failed asserts                                                             |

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

## Run it

You need [uv](https://docs.astral.sh/uv/getting-started/installation/).
It installs Python 3.14 and the packages by itself.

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

A failed test leaves a screenshot of its last page and a trace in
`test-results/`, in a folder named after the test. Every run empties
that folder first. Open a trace with
`uv run playwright show-trace <path to trace.zip>`.

Every run also writes an HTML report, `report/index.html`: every test
with its verdict, and for a failed test its error, its screenshot and a
link to its trace. Open it in your browser.

GitHub runs the same four checks on every push to the main branch and
to every pull request, as `.github/workflows/tests.yml` says, with the
smoke tests (`uv run pytest -m smoke`) first. It keeps `report/` and
`test-results/` as one artifact, `pytest-report`, for 30 days. There
it skips the tests that sign up a customer, unless the repository's
variable `SHOPLAB_ALLOW_SIGN_UP` is `yes`.

Once in a while, and before you call the suite done, read the whole
suite against `docs/level-1-checklist.md` (lesson A1.18).

A test that takes the `random` fixture gets a new seed on every run.
When it fails, its report ends with a section, `shoplab-seed`, that
names the seed. Give it back to make the same numbers again, for
example `uv run pytest tests/api/test_catalogue_pages.py
--shoplab-seed=222941531`. `uv run pytest --help` lists the option.

The suite tests build 1.0 on the web. To test another copy of the
shop, or to sign in to an account that already exists, copy
`.env.example` to `.env` and fill in what you need.

## Tags

| Tag        | The suite at                                           |
| ---------- | ------------------------------------------------------ |
| `a1-start` | The start of Bonus A: this README and the map, no code |
| `a1`       | The end of Part 1, The Level 1 Suite in Python         |
| `a2-l1`    | Lesson A2.1: the suite's own plugin, `plugins/seed.py` |
| `a2`       | Part 2, The Level 2 Framework in Python, so far        |

## Use invented data only

ShopLab is a practice shop that other learners use too. Its data is
readable by them. Use invented names and `@example.com` addresses,
never your own.
