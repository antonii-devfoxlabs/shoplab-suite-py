# What every run is made of

The pipeline is reproducible when the same commit gets the same tools,
in every run, on every machine (lessons 2.8.2 and A2.13). Each tool is
named in one file, so that the name can mean only one thing.

## The pins

| Tool                      | Pinned in                                  | By                                |
| ------------------------- | ------------------------------------------ | --------------------------------- |
| The system, its libraries | `container: image:` in each job that tests | The digest of Microsoft's image   |
| Chromium, Firefox, WebKit | The same image                             | Its Playwright version, `v1.65.3` |
| uv                        | `version:` of `astral-sh/setup-uv`         | A whole version, `0.13.15`        |
| Python                    | `.python-version`                          | A whole version, `3.14.8`         |
| The packages              | `uv.lock`                                  | `uv sync --locked`                |

- **Why Microsoft's image.** A Playwright version finds only the
  browsers made for it, and Microsoft builds an image for every
  version: Ubuntu, the browsers of that version and their system
  libraries. The suite needs nothing else in it, so it has no
  Dockerfile and no registry of its own. Python and the packages come
  from uv, in each run, from the two pins below the image.
- **One digest for every machine.** The digest is the image's index:
  it names one image for `linux/amd64` (GitHub's machines) and one for
  `linux/arm64` (an Arm computer), and Docker takes the one for its
  machine.
- **Every engine is in it.** The image holds Chromium, Firefox and
  WebKit, so a job that runs other engines needs no second image.
- **Git in the image.** The job runs as root, and the suite's folder
  belongs to the runner's user, so git refuses the folder as "dubious
  ownership". A job that runs git trusts the folder in a step of its
  own. Without it, the step Get the history printed "No history yet"
  on a branch that had one.
- **On your computer** uv installs the Python of `.python-version` and
  the packages of `uv.lock`, and `uv run playwright install chromium`
  downloads the browser made for the locked Playwright. Your system
  and your uv are your own; the pipeline's are pinned.
- **`tests/test_code_rules.py`** checks that every image names the
  Playwright version `uv.lock` installs, so half an upgrade is red on
  your computer before the pipeline runs.

## A planned upgrade

A planned upgrade moves one pin, on a day you chose, in a pull request
of its own (lesson 2.8.2).

- **One tool per pull request**, so a red names the tool that made it.
- **Read the release notes** of the new version before the pull
  request.
- **Playwright**: `uv lock --upgrade-package playwright`, then the
  tag and the digest of every `image:` line, in the same pull request.
  Take the digest from `docker buildx imagetools inspect
mcr.microsoft.com/playwright/python:v<version>-noble`, its first
  `Digest:` line.
- **Python**: the new version in `.python-version`.
- **uv**: the new version in every `version:` of `setup-uv`.
- **At least once a month**, so no upgrade is a big one.
- **Both suites in the same week.** shoplab-suite's browser server
  serves only a client with the same first two numbers, so Playwright
  moves in both suites, and in `scripts/browser_server.py`, together
  (`docs/two-suites.md`, lesson A2.16).
