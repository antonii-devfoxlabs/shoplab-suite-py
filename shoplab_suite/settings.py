import os
from pathlib import Path
from typing import Annotated, Literal

from pydantic import HttpUrl, SecretStr, StringConstraints
from pydantic_settings import BaseSettings, SettingsConfigDict

# The suite's folder. The settings files are found from here, wherever
# pytest is started.
SUITE = Path(__file__).parent.parent


# The one setting that picks the others: which shop to test. It comes
# from the terminal or your .env, and is web when neither names one.
class Environment(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="SHOPLAB_",
        env_file=SUITE / ".env",
        env_ignore_empty=True,
        extra="ignore",
    )

    env: Literal["web", "services"] = "web"


# Every setting the suite reads, and what each one may hold (lesson
# 2.3.7). A field reads SHOPLAB_ and its name: url reads SHOPLAB_URL.
# An empty value counts as not set, as in .env.example. A name in a file
# that is not a field stops the run.
class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="SHOPLAB_",
        env_ignore_empty=True,
        extra="forbid",
    )

    env: Literal["web", "services"]
    url: HttpUrl
    accounts: Literal["yes", "none"]
    customer_email: str | None = None
    customer_password: SecretStr | None = None
    allow_sign_up: Literal["yes", "no"] | None = None
    account_pool: (
        Annotated[str, StringConstraints(pattern=r"^[a-z0-9-]+$")] | None
    ) = None
    account_pool_password: SecretStr | None = None
    # A Playwright browser server that draws every page, as
    # ws://127.0.0.1:3000/ (lessons 2.8.8 and A2.15). Empty: each worker
    # starts a browser on this computer
    browser_server: (
        Annotated[str, StringConstraints(pattern=r"^wss?://")] | None
    ) = None


# The layers, from the bottom up: the environment's file, your .env, the
# terminal. A later layer wins. env is passed in, so the file that was
# read always matches it.
environment = Environment().env
settings = Settings(
    _env_file=(SUITE / "config" / f"{environment}.env", SUITE / ".env"),
    env=environment,
)

# GitHub sets CI on its own runners. It is not a ShopLab setting.
runs_on_ci = bool(os.environ.get("CI"))

# This worker's name in a parallel run: gw0, gw1 and so on (lesson
# A1.17). A run with no workers calls itself master, as xdist does.
worker_id = os.environ.get("PYTEST_XDIST_WORKER", "master")

# How many workers this run started; 1 when it started none
worker_count = int(os.environ.get("PYTEST_XDIST_WORKER_COUNT", "1"))

# From the terminal, pydantic-settings reads only the fields' names. A
# misspelt name there would be ignored, and nothing would say so. So
# stop the run, as a misspelt name in a file does.
known = {f"SHOPLAB_{name.upper()}" for name in Settings.model_fields}
unknown = [
    name
    for name in sorted(os.environ)
    if name.upper().startswith("SHOPLAB_") and name.upper() not in known
]
if unknown:
    raise RuntimeError(f"Unknown settings in the terminal: {unknown}")
