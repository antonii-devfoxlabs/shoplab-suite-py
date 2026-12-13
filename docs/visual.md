# Visual tests

A functional test checks what a page says and does. A visual test
checks how it looks: it takes a screenshot and compares it with its
**baseline**, the approved picture kept beside the test (lessons 2.9.1
and A2.15).

Playwright for Python has no `toHaveScreenshot`. Its own source says
the part behind it is not ported. So the suite has a helper of its own,
`shoplab_suite/helpers/visual.py`, which does what Playwright Test's
check does:

| Playwright Test's check does                   | Here                                                    |
| ---------------------------------------------- | ------------------------------------------------------- |
| Waits 0, 100, 250, 500 ms, then 1 s per shot   | `PAUSES_MS`, until a shot matches or two are the same   |
| Stops animations, hides the text cursor        | `page.screenshot(animations="disabled", caret="hide")`  |
| Counts the pixels past the threshold           | pixelmatch 0.4.0, `THRESHOLD = 0.1`                     |
| Writes a missing baseline and fails            | The same, with the message "No baseline yet"            |
| `--update-snapshots`                           | `--update-baselines` (`shoplab_suite/plugins/visual.py`) |
| Actual, expected and diff in the HTML report   | The same three in `test-results/` and in Allure         |

## What runs, and where

| File                        | Screenshot | What it leaves out                     |
| --------------------------- | ---------- | -------------------------------------- |
| `tests/visual/test_home.py` | `home.png` | Nothing: the whole page, top to bottom |

- The tests run only in the browser server's Chromium
  (`uv run python scripts/browser_server.py`, lesson 2.8.8). Without
  `SHOPLAB_BROWSER_SERVER` they are skipped with the reason, and in
  Firefox or WebKit too (`only_browser`).
- The server is the TypeScript suite's own: Microsoft's Playwright
  1.65.1 image for Node.js. Its version shares the first two numbers
  with the suite's Playwright, or the tests refuse to connect;
  `tests/test_code_rules.py` checks it.
- On 14 December 2026 the Python suite's `home.png` was the TypeScript
  suite's `home.png` byte for byte: one server, one picture.
- In the pipeline, the job `visual` starts the same server and runs the
  visual tests against the deployed shop, as a guest. A red keeps the
  pictures as the artifact `visual-results`.
- One baseline per screenshot, in `tests/visual/baselines/`. The name
  has no system in it: the same Linux browser draws every picture,
  whatever system runs the tests.

## Review

A red visual test is read before anything is changed (lesson 2.9.1):

1. Open the test's folder in `test-results/`, or the Allure report:
   `home-actual.png`, `home-expected.png` and `home-diff.png`. The diff
   shows every counted pixel in red, on a faded copy of the page.
2. Not meant: the page has a bug. Report it.
3. Noise: remove its cause (the environment, a mask). Never raise the
   threshold to make one red green.
4. Meant: write that screenshot again, alone, in the pull request that
   changes the page, so the reviewer sees the old and the new picture:

   ```bash
   SHOPLAB_BROWSER_SERVER=ws://127.0.0.1:3000/ \
     uv run pytest tests/visual/test_home.py --update-baselines
   ```

## The browser matrix

The UI tests also run in Firefox, in WebKit and on an emulated phone
(lesson 2.8.7). A pytest run has one device, so each is a run of its
own, with its browser and its device:

```bash
uv run pytest tests/ui --browser firefox --device "Desktop Firefox"
uv run pytest tests/ui --browser webkit --device "Desktop Safari"
uv run pytest tests/ui --browser webkit --device "iPhone SE (3rd gen)"
```

The pipeline's job `browsers` runs the three at night, by the button,
and on a pull request labelled `browsers`, one after another. The course
ran them on its own computer on 14 December 2026: 31 passed in each.
