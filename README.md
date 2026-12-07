# ShopLab suite in Python

The test suite of **Automation QA from Zero**, Level 1, built again in
Python: Bonus A, "The Same Suite in Python", of the devfoxlabs course. It
tests ShopLab, a small practice shop with a web interface and a REST
API, build 1.0: <https://shoplab-beige.vercel.app>.

It holds the same tests as the TypeScript suite,
[shoplab-suite](https://github.com/antonii-devfoxlabs/shoplab-suite) at
its tag `m10`: the same ShopLab pages and flows, the same data, and
files with the same jobs. So you can read the two line by line. The
TypeScript suite runs on Playwright Test; this one runs on pytest, with
the pytest-playwright plugin, and Playwright for Python drives the
browser in both. Every test here passes on ShopLab build 1.0.

## What is here

| Path                 | What                                                       |
| -------------------- | ---------------------------------------------------------- |
| `README.md`          | This file                                                  |
| `docs/runner-map.md` | Each job of Playwright Test, and who does it here (A1.1)  |

The suite grows lesson by lesson through Part 1 of the bonus, "The
Level 1 Suite in Python". Lesson A1.1 starts it with the map in
`docs/`. Lesson A1.2 adds the Python project and the first run.

## Tags

| Tag        | The suite at                                            |
| ---------- | ------------------------------------------------------- |
| `a1-start` | The start of Bonus A: this README and the map, no code  |
| `a1`       | The end of Part 1, The Level 1 Suite in Python          |

## Use invented data only

ShopLab is a practice shop that other learners use too. Its data is
readable by them. Use invented names and `@example.com` addresses,
never your own.
