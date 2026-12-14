# Where each job of the runner goes in Python

The TypeScript suite runs on Playwright Test: one package that finds,
runs and reports the tests, and also gives them their fixtures, their
settings and their evidence. Playwright, the library under it, drives
the browser.

In Python, the same library drives the browser, with the same methods
in `snake_case`. The runner's jobs are shared out: pytest finds, runs
and reports the tests; the pytest-playwright plugin gives them a
browser, a context and a page; other plugins add what pytest does not
do by itself. The column "Lesson" says which lesson of Bonus A builds
each row into this suite.

## The test files

| In shoplab-suite                            | In shoplab-suite-py                                                        | Who does it               | Lesson      |
| ------------------------------------------- | -------------------------------------------------------------------------- | ------------------------- | ----------- |
| `npx playwright test`                       | `uv run pytest`                                                            | pytest                    | A1.2        |
| Files `tests/**/*.spec.ts`                  | Files `test_*.py`, functions `test_…`                                      | pytest                    | A1.2, A1.3  |
| `test()`, `test.describe()`                 | A function; a module or a class                                            | pytest                    | A1.3, A1.11 |
| `async`, `await`                            | None: the sync API                                                         | Playwright                | A1.3        |
| `{ page }`, `{ context }`                   | Fixtures `page`, `context`, `browser`                                      | pytest-playwright         | A1.3, A1.7  |
| `{ request }`                               | `api_request`, a fixture in `conftest.py`                                  | You, with Playwright      | A1.10       |
| `page.request`                              | `page.request`                                                             | Playwright                | A1.10       |
| `page.request` calls in the trace           | In no trace: `add_to_cart` puts the answer in its failure                  | You, with pytest          | A1.16       |
| `request.post(url, { data })`               | `api_request.post(url, data=…)`                                            | Playwright                | A1.10       |
| `await response.json()`, an object          | `response.json()`, a dictionary                                            | Playwright                | A1.10       |
| `response.headers()`                        | `response.headers`, without brackets                                       | Playwright                | A1.10       |
| A shape with `expect.any(Number)`           | A Pydantic model, `model_validate`                                         | Pydantic                  | A1.10       |
| A helper, `helpers/cart.ts`                 | A function in `shoplab_suite/helpers/cart.py`                              | Python                    | A1.10       |
| `expect` in a helper explains a failure     | `assert`, with `register_assert_rewrite` in `shoplab_suite/__init__.py`    | pytest                    | A1.14       |
| Your fixtures, `fixtures/shop.ts`           | `@pytest.fixture` in a `conftest.py`; the pages' in `tests/ui/conftest.py` | pytest                    | A1.7, A1.14 |
| `test.beforeEach`, `afterEach`              | A fixture with `autouse=True`, `yield`                                     | pytest                    | A1.7        |
| Fixture scope `"worker"`                    | `scope="session"`: one session per worker                                  | pytest, pytest-xdist      | A1.7, A1.17 |
| `expect(locator)`, page, response           | `expect(…)`                                                                | Playwright                | A1.5        |
| `expect(value).toBe(…)`                     | `assert`                                                                   | pytest                    | A1.5        |
| `expect.poll(…)`                            | A loop: read, pause, read again                                            | You, with Playwright      | A1.5        |
| `test.setTimeout(60_000)`, `test.slow()`    | `@pytest.mark.timeout(60)` on the test                                     | pytest-timeout            | A1.8        |
| `{ timeout: 10_000 }` on one step           | `timeout=10_000` on one step                                               | Playwright                | A1.8        |
| `tag: "@SL-4"`, `--grep`                    | Markers, `-m`                                                              | pytest                    | A1.11       |
| A tag on a whole `describe`                 | A marker on the class, or `pytestmark` in the module                       | pytest                    | A1.11       |
| `for (const phoneCase of …)`, a test each   | `@pytest.mark.parametrize`, `pytest.param(…, id=…)`                        | pytest                    | A1.11       |
| `crypto.randomUUID()`                       | `uuid.uuid4()`                                                             | Python, `uuid`            | A1.11       |
| `test.extend` in one spec file              | A fixture in that test module                                              | pytest                    | A1.11       |
| `test.use({ storageState })` in a file      | `pytestmark`: the `browser_context_args` marker and `usefixtures`          | pytest-playwright, pytest | A1.12       |
| `request.storageState({ path })`            | `storage_state(path=…)`                                                    | Playwright                | A1.12       |
| `test.only`, `--forbid-only`                | No `only`: name the test to run                                            | pytest                    | A1.4        |
| `getByRole(…, { name, exact })`             | `get_by_role(…, name=…, exact=True)`                                       | Playwright                | A1.6        |
| `.first()`, `.last()`                       | `.first`, `.last`, without brackets                                        | Playwright                | A1.6        |
| `/\d+$/i`, a pattern                        | `re.compile(r"…", re.IGNORECASE)`                                          | Python, `re`              | A1.6        |
| `page.waitForResponse(…)`, then `await` it  | `with page.expect_response(…) as …:` around the step                       | Playwright                | A1.9        |
| `context.waitForEvent("page")`, `"popup"`   | `context.expect_page()`, `page.expect_popup()`                             | Playwright                | A1.9        |
| `page.on("dialog", async (dialog) => …)`    | `page.on("dialog", …)` with a plain function                               | Playwright                | A1.9        |
| `response.status()`, `dialog.message()`     | `response.status`, `dialog.message`, without brackets                      | Playwright                | A1.9        |
| `route.fulfill({ status: 500 })`            | `route.fulfill(status=500)`                                                | Playwright                | A1.9        |
| `route.continue()`, `route.abort()`         | `route.continue_()`, `route.abort()`                                       | Playwright                | A1.9        |
| A promise the route handler awaits          | A handler that waits until a flag is set                                   | You, with Playwright      | A1.9        |
| A page object, `class CataloguePage`        | A class in `shoplab_suite/pages/catalogue_page.py`                         | Python                    | A1.14       |
| A component object, `class SiteHeader`      | A class in `shoplab_suite/components/site_header.py`                       | Python                    | A1.14       |
| `constructor(page: Page)`                   | `def __init__(self, page: Page) -> None:`                                  | Python                    | A1.14       |
| `readonly heading: Locator`, `this.heading` | `self.heading`, set in `__init__`                                          | Python                    | A1.14       |
| `new CartTable(page)`                       | `CartTable(page)`                                                          | Python                    | A1.14       |
| `export class …`                            | Nothing: every name in a module can be imported                            | Python                    | A1.14       |

## `playwright.config.ts`

| In shoplab-suite                            | In shoplab-suite-py                                             | Who does it       | Lesson       |
| ------------------------------------------- | --------------------------------------------------------------- | ----------------- | ------------ |
| `testDir: "./tests"`                        | `testpaths` in `pyproject.toml`                                 | pytest            | A1.13        |
| A typo in the config fails `tsc`            | `strict = true` in `pyproject.toml`                             | pytest            | A1.13        |
| `workers`, unset: half the logical cores    | `-n auto` in `addopts`: a worker per logical core               | pytest-xdist      | A1.17        |
| `fullyParallel: true`, one test at a time   | `--dist load`; `--dist loadgroup` in `addopts` since A2.10      | pytest-xdist      | A1.17, A2.10 |
| `timeout` (each test's deadline)            | `timeout = "30"` in `pyproject.toml`                            | pytest-timeout    | A1.8         |
| `retries: 0`                                | No `--reruns` on your computer; the pipeline reruns once        | pytest            | A1.1, A2.9   |
| `expect: { timeout }`                       | `expect.set_options` in `conftest.py`                           | Playwright        | A1.8         |
| `reporter: list`                            | pytest's own lines, `-v`                                        | pytest            | A1.4         |
| `reporter: html`, `playwright-report/`      | `--alluredir report/allure-results` in `addopts`; Allure Report | allure-pytest     | A1.18, A2.11 |
| `reporter: json`, `results.json`            | `--junitxml report/junit.xml` in `addopts`                      | pytest            | A2.11        |
| `baseURL`                                   | A `base_url` fixture in `conftest.py`, from the settings        | pytest            | A2.5         |
| `settings.SHOPLAB_URL`                      | `settings.url`, from `SHOPLAB_URL`                              | pydantic-settings | A2.5         |
| `locale: "en-US"`                           | `browser_context_args` in `conftest.py`                         | pytest-playwright | A1.7         |
| `actionTimeout`, `navigationTimeout`        | A `context` fixture in `conftest.py`                            | Playwright        | A1.8         |
| `screenshot`, `trace`                       | `--screenshot`, `--tracing` in `addopts`                        | pytest-playwright | A1.16        |
| `video: "retain-on-failure"`                | `--video retain-on-failure`, for one run                        | pytest-playwright | A1.16        |
| `outputDir`, emptied every run              | `--output`, emptied every run                                   | pytest-playwright | A1.16        |
| `projects`: setup, `dependencies`           | A session fixture, `shared_customer`: once per worker           | pytest            | A1.12, A1.17 |
| `devices["Desktop Chrome"]`                 | `--device` in `addopts`                                         | pytest-playwright | A1.13        |
| A project per browser                       | `--browser`, once per browser                                   | pytest-playwright | A1.13        |
| A project with its own device               | A pytest run per device: `--browser` and `--device` together    | pytest-playwright | A2.15        |
| `connectOptions`, a browser server          | The fixture `connect_options` in `conftest.py`                  | pytest-playwright | A2.15        |
| `parseEnv` of `.env`, `config/<env>.env`    | `_env_file=` of `Settings`, in `shoplab_suite/settings.py`      | pydantic-settings | A2.5         |
| `process.env`, in `config/settings.ts` only | `os.environ`, in `shoplab_suite/settings.py` only               | Ruff, TID251      | A2.5         |

## Commands

| In shoplab-suite                        | In shoplab-suite-py                                                                                       | Who does it               | Lesson       |
| --------------------------------------- | --------------------------------------------------------------------------------------------------------- | ------------------------- | ------------ |
| `npx playwright test cart.spec.ts`      | `uv run pytest tests/ui/test_cart.py`                                                                     | pytest                    | A1.4         |
| `cart.spec.ts:6`, a line number         | A node id: `"file.py::test_name[chromium]"`                                                               | pytest                    | A1.4         |
| `--list`                                | `--collect-only -q`                                                                                       | pytest                    | A1.4         |
| `-g "desk"`, the title                  | `-k desk`, the names; `and`, `or`, `not`                                                                  | pytest                    | A1.4         |
| `--grep "@SL-4"`                        | `-m sl4`; `and`, `or`, `not`                                                                              | pytest                    | A1.11        |
| `--grep-invert "@smoke"`                | `-m "not smoke"`                                                                                          | pytest                    | A1.11        |
| The tags, in `README.md`                | `--markers`, from `pyproject.toml`                                                                        | pytest                    | A1.11        |
| `--headed`                              | `--headed`                                                                                                | pytest-playwright         | A1.4         |
| `slowMo` in `launchOptions`             | `--slowmo 500`                                                                                            | pytest-playwright         | A1.4         |
| `--debug`                               | `PWDEBUG=1` before the command                                                                            | Playwright                | A1.4         |
| `page.pause()`                          | `page.pause()`, in a headed run                                                                           | Playwright                | A1.4         |
| `--debug` turns off the deadline        | `--timeout 0`, beside `PWDEBUG=1`                                                                         | pytest-timeout            | A1.8         |
| Exit code 1 for any red run             | Exit codes 0 to 6, one per reason                                                                         | pytest                    | A1.4         |
| `--repeat-each=2`                       | `--count=2`                                                                                               | pytest-repeat             | A1.16        |
| `--last-failed`                         | `--lf`                                                                                                    | pytest                    | A1.16        |
| `npx playwright codegen`                | `playwright codegen --target python-pytest`                                                               | Playwright                | A1.6         |
| Follow the `import` of a fixture        | `--fixtures`, `--fixtures-per-test`                                                                       | pytest                    | A1.7         |
| `console.log` shows in the output       | `-s`, to see what tests print                                                                             | pytest                    | A1.7         |
| `[setup]` first in every run            | `--setup-show`: `SETUP S shared_customer`                                                                 | pytest                    | A1.12        |
| `npx playwright show-report`            | `npx --yes allure@3.34.1 generate --clean`, then open `report/allure/index.html`; `playwright show-trace` | Allure Report, Playwright | A2.11, A1.16 |
| `--workers=2`                           | `-n 2`                                                                                                    | pytest-xdist              | A1.17        |
| `--workers=1`                           | `-n 1`; `-n 0` for no workers at all                                                                      | pytest-xdist              | A1.17        |
| A whole file per worker, the default    | `--dist loadfile`                                                                                         | pytest-xdist              | A1.17        |
| "Executed in Worker #2" in the report   | `-v`: `[gw2]` in front of the test                                                                        | pytest-xdist              | A1.17        |
| `SHOPLAB_URL=… npx playwright test`     | `SHOPLAB_URL=… uv run pytest`                                                                             | pydantic-settings         | A2.5         |
| `SHOPLAB_ENV=services npx playwright …` | `SHOPLAB_ENV=services uv run pytest`                                                                      | pydantic-settings         | A2.5         |
| `npm run settings`                      | `uv run python -m shoplab_suite.show_settings`                                                            | Python                    | A2.5         |

## The checks that read the code

| In shoplab-suite                    | In shoplab-suite-py                                | Who does it | Lesson |
| ----------------------------------- | -------------------------------------------------- | ----------- | ------ |
| `npx tsc --noEmit`                  | `uv run mypy .`                                    | mypy        | A1.15  |
| `"strict": true` in `tsconfig.json` | `strict = true` under `[tool.mypy]`                | mypy        | A1.15  |
| `npm run lint`, oxlint              | `uv run ruff check`                                | Ruff        | A1.15  |
| `npm run format`, Prettier          | `uv run ruff format`                               | Ruff        | A1.15  |
| `prettier --check .`                | `uv run ruff format --check`                       | Ruff        | A1.15  |
| `"printWidth": 78`                  | `line-length = 78` under `[tool.ruff]`             | Ruff        | A1.15  |
| `npm run check`                     | The four commands in the README, in order          | You         | A1.15  |
| `no-floating-promises`              | Nothing to await; a step nobody calls is `B018`    | Ruff        | A1.15  |
| `no-unsafe-return`                  | `warn_return_any`, part of `strict`                | mypy        | A1.15  |
| `no-explicit-any`                   | `disallow_any_explicit = true`                     | mypy        | A1.15  |
| `setTimeout`                        | `time.sleep`, a banned call (`TID251`)             | Ruff        | A1.15  |
| `waitForTimeout`, `pause`           | `tests/test_code_rules.py`                         | pytest      | A1.15  |
| `ban-ts-comment`                    | `tests/test_code_rules.py`: `type: ignore`, `noqa` | pytest      | A1.15  |

## The workflow, `.github/workflows/tests.yml`

| In shoplab-suite                              | In shoplab-suite-py                                                | Who does it        | Lesson       |
| --------------------------------------------- | ------------------------------------------------------------------ | ------------------ | ------------ |
| `actions/setup-node@v7`, `.nvmrc`             | `astral-sh/setup-uv@v10.4.2`; uv reads `.python-version`           | uv                 | A1.18        |
| `npm ci`                                      | `uv sync --locked`                                                 | uv                 | A1.18        |
| `npx playwright install --with-deps chromium` | None since A2.13: the job's image holds the browser                | Microsoft          | A2.13        |
| `npm run smoke`, `--grep @smoke`              | `uv run pytest -m smoke`                                           | pytest             | A1.18        |
| `npm run check`                               | The four commands of the README, in one step                       | Ruff, mypy, pytest | A1.18        |
| `skipSignUpOnCiUnlessAllowed()`               | `skip_sign_up_on_ci_unless_allowed()`, `pytest.skip`               | pytest             | A1.18        |
| The artifact `playwright-report`              | The artifact `allure-report`: `report/allure/` and `test-results/` | GitHub             | A1.18, A2.12 |

## Extending the runner

Playwright Test is extended with fixtures, reporters and its config. pytest
is extended with hooks: functions with fixed names that pytest calls at
fixed moments of a run, in `conftest.py` or in a plugin module.

| In shoplab-suite                           | In shoplab-suite-py                                          | Who does it      | Lesson |
| ------------------------------------------ | ------------------------------------------------------------ | ---------------- | ------ |
| Your fixtures, built with `test.extend`    | Fixtures in a plugin module, `shoplab_suite/plugins/seed.py` | pytest           | A2.1   |
| `fixtures/random.ts`, the `random` fixture | The `random` fixture in `shoplab_suite/plugins/seed.py`      | You, with pytest | A2.1   |
| `helpers/random.ts`, a seeded generator    | `random.Random(seed)`                                        | Python, `random` | A2.1   |
| `SHOPLAB_SEED=…` before the command        | `--shoplab-seed=…`, added by `pytest_addoption`              | pytest           | A2.1   |
| `testInfo.attach("seed", …)`               | A section of a red's report: `pytest_runtest_makereport`     | pytest           | A2.1   |
| `npm run settings`, the settings of a run  | `pytest_report_header`: a line at the top of the run         | pytest           | A2.1   |
| A reporter's `onTestEnd`, `onEnd` (2.7.1)  | Hooks: `pytest_runtest_logreport`, `pytest_terminal_summary` | pytest           | A2.1   |
| An installed reporter, a package           | A package with a `pytest11` entry point, named in `plugins:` | pytest           | A2.1   |

## The framework's layout

The TypeScript suite keeps each layer in a folder of its own at the top
and imports it by a relative path. In Python an import is found by its
first name, so the layers live in one package, and the fixtures in a
`conftest.py` per folder of tests (lesson A2.2).

| In shoplab-suite                                | In shoplab-suite-py                                           | Who does it  | Lesson |
| ----------------------------------------------- | ------------------------------------------------------------- | ------------ | ------ |
| `pages/`, `components/`, `helpers/` at the top  | `shoplab_suite/pages/`, `components/`, `helpers/`, `plugins/` | Python       | A2.2   |
| `import … from "../../pages/catalogue-page.ts"` | `from shoplab_suite.pages.catalogue_page import …`            | Python       | A2.2   |
| `playwright.config.ts`                          | The root `conftest.py`, with `pyproject.toml`                 | pytest       | A2.2   |
| `fixtures/customers.ts`                         | `tests/conftest.py`                                           | pytest       | A2.2   |
| `fixtures/pages.ts`, `fixtures/shop.ts`         | `tests/ui/conftest.py`                                        | pytest       | A2.2   |
| `mergeTests(pages, customers)`                  | Nothing: a test sees every `conftest.py` above it             | pytest       | A2.2   |
| `extend` that swaps `customerRequest`           | A fixture of the same name in `tests/ui/conftest.py`          | pytest       | A2.2   |
| `type Customer` in a fixtures file              | `class Customer` in `shoplab_suite/helpers/customers.py`      | Python       | A2.2   |
| The lint's layer rule in `.oxlintrc.json`       | `tests/test_code_rules.py`, and Ruff's `TID252`               | pytest, Ruff | A2.2   |

## The API layer

Both suites send every request through a client in a folder `api`, and
read every response through a schema or a model (lessons 2.2.9, 2.2.10
and A2.4). Python's names are in snake_case and the shop's in
camelCase, so the models also translate the names.

| In shoplab-suite                            | In shoplab-suite-py                                 | Who does it    | Lesson |
| ------------------------------------------- | --------------------------------------------------- | -------------- | ------ |
| `api/cart-api.ts`, `class CartApi`          | `shoplab_suite/api/cart_api.py`, `class CartApi`    | Python         | A2.4   |
| `z.object({ … })`, a schema                 | A model of `ShopModel`, a Pydantic class            | Pydantic       | A2.4   |
| `z.infer<typeof cartSchema>`, the type      | Nothing: the model is the type                      | Pydantic, mypy | A2.4   |
| `readCart`: `.parse(await response.json())` | `read_cart`: `model_validate_json(response.body())` | Pydantic       | A2.4   |
| `z.strictObject`: an unknown field refused  | `extra="forbid"` in `model_config`                  | Pydantic       | A2.4   |
| `.optional()`                               | `\| None = None`                                    | Pydantic       | A2.4   |
| `type OrderRequest`: a type only            | `class OrderRequest(ShopRequest)`, checked by mypy  | Pydantic, mypy | A2.4   |
| `data: details`, the same names as the shop | `data=details.model_dump(by_alias=True)`: camelCase | Pydantic       | A2.4   |
| The lint's `api/**` override                | `test_api_clients_import_nothing_from_above`        | pytest         | A2.4   |

## Gherkin, on the branch `bdd-prototype`

Both suites tried Gherkin on a branch of that name and keep it there
(lessons 2.2.7, 2.2.8 and A2.3). The TypeScript prototype turns each
scenario into a spec file before the run; pytest-bdd makes the test
while pytest collects, and finds each step as a fixture.

| In shoplab-suite                           | In shoplab-suite-py                                        | Who does it | Lesson |
| ------------------------------------------ | ---------------------------------------------------------- | ----------- | ------ |
| playwright-bdd 9.2.1                       | pytest-bdd 9.0.1                                           | You, uv     | A2.3   |
| `features/orders.feature`, tag `@SL-8`     | The same scenario, tag `@sl8`: a tag becomes a marker      | pytest-bdd  | A2.3   |
| `defineBddConfig({ features, steps })`     | `bdd_features_base_dir`, and `scenarios("orders.feature")` | pytest-bdd  | A2.3   |
| `bddgen` and the folder `.features-gen`    | Nothing: `scenarios()` makes the tests at collection       | pytest-bdd  | A2.3   |
| `createBdd(test)`: `Given`, `When`, `Then` | `@given`, `@when`, `@then` from `pytest_bdd`               | pytest-bdd  | A2.3   |
| A step asks for the shop's fixtures        | A step is a fixture, and asks for fixtures by name         | pytest      | A2.3   |
| `{string}`, a Cucumber expression          | `parsers.parse('the order says "{status}"')`               | pytest-bdd  | A2.3   |
| The keyword does not count                 | The keyword counts; `And` and `But` take the one above     | pytest-bdd  | A2.3   |
| `Missing step definitions`, before any run | `StepDefinitionNotFoundError`, when the test runs          | pytest-bdd  | A2.3   |
| `Multiple definitions matched`, no run     | No error: one of the steps runs                            | pytest-bdd  | A2.3   |

## The settings

Both suites read every setting once, in layers, and check it (lessons
2.3.7 and A2.5). The names are the same: `SHOPLAB_ENV=services` picks
the services in either suite.

| In shoplab-suite                           | In shoplab-suite-py                                             | Who does it       | Lesson |
| ------------------------------------------ | --------------------------------------------------------------- | ----------------- | ------ |
| `config/settings.ts`                       | `shoplab_suite/settings.py`                                     | You               | A2.5   |
| `z.strictObject({ SHOPLAB_URL: … })`       | `class Settings(BaseSettings)`, `env_prefix="SHOPLAB_"`         | pydantic-settings | A2.5   |
| `z.enum(["web", "services"])`              | `Literal["web", "services"]`                                    | Pydantic          | A2.5   |
| `z.url({ protocol: /^https?$/ })`          | `HttpUrl`                                                       | Pydantic          | A2.5   |
| The password shown as `(hidden)`           | `SecretStr`: printed as stars, read with `get_secret_value()`   | Pydantic          | A2.5   |
| `{ ...file, ...dotEnv, ...terminal }`      | The sources' order: the terminal, then `.env`, then the file    | pydantic-settings | A2.5   |
| An empty value counts as not set           | `env_ignore_empty=True`                                         | pydantic-settings | A2.5   |
| A misspelt name in any layer stops the run | In a file: `extra="forbid"`; in the terminal: the suite's check | You               | A2.5   |
| `throw new Error(...)` at module load      | A `ValidationError` while pytest loads `conftest.py`            | pytest            | A2.5   |
| `runsOnCi`                                 | `runs_on_ci`                                                    | You               | A2.5   |
| `skipWithoutAccounts()`                    | `skip_without_accounts()`                                       | pytest            | A2.5   |

## Failures that explain themselves

Playwright Test lets a suite add its own checks to `expect`. Playwright
for Python does not, so the suite's status check is a function of its
own (lessons 2.3.8 and A2.6).

| In shoplab-suite                            | In shoplab-suite-py                                      | Who does it       | Lesson |
| ------------------------------------------- | -------------------------------------------------------- | ----------------- | ------ |
| `api/expect.ts`, `baseExpect.extend({ … })` | `shoplab_suite/api/expect_status.py`, a helper assertion | You               | A2.6   |
| `await expect(response).toHaveStatus(201)`  | `expect_status(response, 201)`                           | You               | A2.6   |
| The matcher's `message`                     | `pytest.fail(message)`                                   | pytest            | A2.6   |
| The red points at the line that called it   | `__tracebackhide__ = True`                               | pytest            | A2.6   |
| `response.json().catch(() => null)`         | `except ValidationError`                                 | Pydantic          | A2.6   |
| `expect(value, "why").toMatch(…)`           | `assert value, "why"`: the message above pytest's values | pytest            | A2.6   |
| `expect(locator, "why")`                    | `expect(locator, "why")`: the message replaces line one  | Playwright        | A2.6   |
| `expect.soft(…)`, any value                 | `expect.soft(…)`: a page, a locator or a response only   | pytest-playwright | A2.6   |
| A check of each name in a loop              | `with subtests.test(name=name):`                         | pytest            | A2.6   |
| `test.step`, `step.attach`                  | Not yet: lesson A2.10                                    | -                 | A2.10  |

## Data across workers

Playwright Test numbers its workers and has a setup project that runs
once before them. pytest-xdist names its workers, and has neither, so
the suite builds both (lessons 2.4.3, 2.4.8, 2.4.9 and A2.7).

| In shoplab-suite                          | In shoplab-suite-py                                               | Who does it | Lesson |
| ----------------------------------------- | ----------------------------------------------------------------- | ----------- | ------ |
| `helpers/account-pool.ts`                 | `shoplab_suite/helpers/account_pool.py`                           | You         | A2.7   |
| `test.info().parallelIndex`, a number     | `worker_number(worker_id)`: `gw3` is 3, `master` is 0             | You, xdist  | A2.7   |
| `config.workers`                          | `worker_count`, from `PYTEST_XDIST_WORKER_COUNT`                  | xdist       | A2.7   |
| The `seed` project, `tests/seed.setup.ts` | The autouse session fixture `account_pool` in `tests/conftest.py` | You         | A2.7   |
| Runs once, before every worker            | `FileLock` in the run's shared folder, and a mark that it is done | filelock    | A2.7   |
| `helpers/seed-pool.ts`                    | `shoplab_suite/helpers/seed_pool.py`                              | You         | A2.7   |
| `ListFile`, `{ name, mimeType, buffer }`  | `FilePayload`, a dictionary with the same three keys              | Playwright  | A2.7   |
| `multipart: { list }`                     | `multipart={"list": shopping_list}`                               | Playwright  | A2.7   |
| `Buffer.alloc(100_001)`                   | `bytes(100_001)`                                                  | Python      | A2.7   |
| `test.info().outputPath(name)`            | `tmp_path / name`: the test's own temporary folder                | pytest      | A2.7   |
| `helpers/pdf-text.ts`, pdf-parse          | `shoplab_suite/helpers/pdf_text.py`, pypdf                        | You         | A2.7   |

## Flaky tests: burn-in and random order

Playwright Test repeats tests, picks the changed ones, and shuffles
them by itself. pytest does each with a plugin, or with git
(lessons 2.6.2, 2.6.4 and A2.8, `docs/flakiness.md`).

| In shoplab-suite                      | In shoplab-suite-py                                             | Who does it     | Lesson |
| ------------------------------------- | --------------------------------------------------------------- | --------------- | ------ |
| `--repeat-each=10`                    | `--count=10`                                                    | pytest-repeat   | A2.8   |
| `--only-changed=origin/main`          | `git diff --name-only origin/main...HEAD -- "tests/*test_*.py"` | git             | A2.8   |
| Test files that import a changed file | Not selected: only the changed test files                       | Nobody          | A2.8   |
| The `burn-in` job                     | The `burn-in` job, the same rule                                | GitHub Actions  | A2.8   |
| `--shuffle`, on request               | A random order on every run                                     | pytest-randomly | A2.8   |
| `--shuffle=<seed>`                    | `-n 0 --randomly-seed=<seed>`                                   | pytest-randomly | A2.8   |
| `--workers=1`                         | `-n 0`                                                          | pytest-xdist    | A2.8   |
| `readonly ListedProduct[]`            | `tuple[ListedProduct, ...]`                                     | mypy            | A2.8   |
| `toSorted()`                          | `sorted()`                                                      | Python          | A2.8   |

## Flaky tests: reruns and quarantine

The TypeScript suite's retry and quarantine, in pytest (lessons 2.6.7,
2.6.8 and A2.9, `docs/flakiness.md`).

| In shoplab-suite                      | In shoplab-suite-py                            | Who does it             | Lesson |
| ------------------------------------- | ---------------------------------------------- | ----------------------- | ------ |
| `--retries=1`                         | `--reruns 1`                                   | pytest-rerunfailures    | A2.9   |
| `--fail-on-flaky-tests`               | `--fail-on-flaky`, with workers too            | `plugins/flaky.py`      | A2.9   |
| A retry in a new worker               | A rerun in the same process                    | pytest-rerunfailures    | A2.9   |
| The tag `@quarantine`                 | `@pytest.mark.quarantine(owner, issue, until)` | pytest                  | A2.9   |
| `npm run quarantine`                  | `uv run pytest --quarantine-check`             | `plugins/quarantine.py` | A2.9   |
| `--grep-invert @quarantine`           | `-m "not quarantine"`                          | pytest                  | A2.9   |
| `--grep @quarantine --repeat-each=10` | `-m quarantine --count=10`                     | pytest-repeat           | A2.9   |
| `--pass-with-no-tests`                | `\|\| test $? -eq 5`                           | the shell               | A2.9   |

## Speed

The TypeScript suite's profile, ways of sharing out, last failures,
selection and shards, in pytest (lessons 2.7.1, 2.7.2, 2.7.3, 2.7.7,
A2.10 and A2.14, `docs/speed.md`).

| In shoplab-suite                             | In shoplab-suite-py                                          | Who does it              | Lesson |
| -------------------------------------------- | ------------------------------------------------------------ | ------------------------ | ------ |
| `npm run profile`, the slowest tests         | `--durations=5`: the slowest setup, call, teardown           | pytest                   | A2.10  |
| `fullyParallel: true`, one test at a time    | `--dist loadgroup`: single tests, and the groups             | pytest-xdist             | A2.10  |
| `describe.configure({ mode: "default" })`    | `pytest.mark.xdist_group("name")`, with `loadgroup`          | pytest-xdist             | A2.10  |
| `--last-failed`                              | `--lf`; `--ff` runs them first, then the rest                | pytest                   | A2.10  |
| `--only-changed`, the changed files          | `--testmon`: the tests that ran the changed lines            | pytest-testmon           | A2.10  |
| `--list` with `--only-changed`               | `--testmon --co -q`                                          | pytest-testmon           | A2.10  |
| Test files that import a changed file        | Tests that ran a changed line, on your computer only         | pytest-testmon           | A2.10  |
| `--shard=1/3`, a third of the tests by count | `--splits 3 --group 1`, a third of the stored time           | pytest-split             | A2.14  |
| Every shard, the same list                   | `--splitting-algorithm least_duration`                       | pytest-split             | A2.14  |
| A red shard again, in the same order         | `--randomly-seed=${{ github.run_id }}`, then locally `-n 0`  | pytest-randomly          | A2.14  |
| `config.shard?.current` in the account names | The `shard` fixture, from `--group`                          | The suite                | A2.14  |
| `merge-reports`, one report from every shard | `scripts/summary.py` with every JUnit XML; one Allure report | The suite, Allure Report | A2.14  |

## Reports

The TypeScript suite's report, summary and history, in pytest (lessons
2.3.8, 2.8.4, A2.11 and A2.12, `docs/reports.md`).

| In shoplab-suite                           | In shoplab-suite-py                                 | Who does it   | Lesson |
| ------------------------------------------ | --------------------------------------------------- | ------------- | ------ |
| `test.step("…", async () => …)`            | `with allure.step("…"):`                            | allure-pytest | A2.11  |
| `testInfo.attach("seed", { body })`        | `allure.attach(body, name="seed")`                  | allure-pytest | A2.11  |
| Every action and check, a step of its own  | Only the steps you name; the trace has every action | allure-pytest | A2.11  |
| The screenshot, on the test's report page  | `shoplab_suite/plugins/evidence.py` attaches it     | The suite     | A2.11  |
| `scripts/summary.ts`, from `results.json`  | `scripts/summary.py`, from `report/junit.xml`       | The suite     | A2.12  |
| `scripts/history.ts`, the branch `history` | Allure's `history.jsonl`, on the branch `history`   | Allure Report | A2.12  |
| `scripts/notify.ts`, `config/triage.ts`    | Not translated: the team keeps one notice, one rota | Nobody        | A2.12  |

## The run's tools

What each run is made of, pinned, in TypeScript and in Python (lessons
2.8.2, 2.8.7 and A2.13, `docs/pipeline.md`).

| In shoplab-suite                               | In shoplab-suite-py                                     | Who does it    | Lesson |
| ---------------------------------------------- | ------------------------------------------------------- | -------------- | ------ |
| `ci/Dockerfile`, built by `image.yml`          | None: Microsoft's image for the locked Playwright       | Microsoft      | A2.13  |
| The suite's image in GHCR, pinned by digest    | `mcr.microsoft.com/playwright/python`, pinned by digest | GitHub Actions | A2.13  |
| Node.js, `FROM node:…@sha256:…` in the image   | Python, `.python-version` with a whole version          | uv             | A2.13  |
| npm, the image's own                           | uv, `version:` of `setup-uv`                            | GitHub Actions | A2.13  |
| `npm ci`, from `package-lock.json`             | `uv sync --locked`, from `uv.lock`                      | uv             | A1.18  |
| `npx playwright install --with-deps` in images | Already in the image, for its Playwright version        | Microsoft      | A2.13  |
| A second image for Firefox and WebKit          | The same image: it holds every engine                   | Microsoft      | A2.13  |
| Half an upgrade, red in the pipeline           | Red first in `tests/test_code_rules.py`                 | The suite      | A2.13  |

## What Playwright Test has and Python does not

The runner's own features, and what stands in for each here (lesson
A2.15, `docs/visual.md`).

| In shoplab-suite                              | In shoplab-suite-py                                                | Who does it             | Lesson |
| --------------------------------------------- | ------------------------------------------------------------------ | ----------------------- | ------ |
| `expect(page).toHaveScreenshot("home.png")`   | `expect_screenshot(page, "home.png")`, a fixture of `tests/visual` | The suite, pixelmatch   | A2.15  |
| `snapshotPathTemplate`                        | `BASELINES` in `tests/visual/conftest.py`                          | The suite               | A2.15  |
| `--update-snapshots`                          | `--update-baselines`, from `plugins/visual.py`                     | The suite               | A2.15  |
| `toHaveScreenshot: { threshold: 0.1 }`        | `THRESHOLD = 0.1` in `helpers/visual.py`                           | pixelmatch              | A2.15  |
| The visual project, Chromium only             | `pytest.mark.only_browser("chromium")` in the test file            | pytest-playwright       | A2.15  |
| `npm run browser-server`                      | `uv run python scripts/browser_server.py`, the same server         | Docker, Playwright      | A2.15  |
| The projects `firefox`, `webkit`, `phone`     | Three runs: `--browser` with `--device`, the `browsers` job        | pytest-playwright       | A2.15  |
| UI mode, `npx playwright test --ui`           | Not translated: `--headed`, `PWDEBUG=1`, `show-trace` (A1.4, A1.16) | Playwright              | A2.15  |
| Component tests                               | None here: they stay with the components, in shoplab-services      | Vitest, in that project | A2.15  |
| `merge-reports`                               | `scripts/summary.py` with many files, one Allure report            | The suite, Allure       | A2.14  |

## Two suites, one shop

What the two suites share when they test one shop, and how each keeps
out of the other's way (lesson A2.16, `docs/two-suites.md`).

| In shoplab-suite                        | In shoplab-suite-py                                  | Who does it | Lesson |
| --------------------------------------- | ---------------------------------------------------- | ----------- | ------ |
| `ana-k7.worker-0.customer@example.com`  | `ana-k7.py.worker-0.customer@example.com`            | You         | A2.16  |
| `@playwright/test` 1.65 in `package.json` | `playwright` 1.65 in `uv.lock`: upgraded together  | You         | A2.16  |
| `docs/level-2-checklist.md`             | `docs/level-2-checklist.md`, with this suite's evidence | You      | A2.16  |
