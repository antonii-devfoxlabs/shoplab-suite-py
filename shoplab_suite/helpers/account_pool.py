from dataclasses import dataclass
from typing import Literal

from shoplab_suite.settings import settings

# The account pool: accounts signed up once, through the API, by the
# account_pool fixture in tests/conftest.py. Each worker signs in to
# accounts of its own, so two tests that run at the same time never
# share one, and CI signs nobody up (lessons 2.4.3 and A2.7).

# What an account is for in a test. A worker has one of each.
type Role = Literal["customer", "second-customer"]
ROLES: list[Role] = ["customer", "second-customer"]


@dataclass
class PoolAccount:
    email: str
    password: str


# True when the settings name a pool and give its password: then a
# test's own customer comes from it, not from a sign-up
has_account_pool = bool(
    settings.account_pool and settings.account_pool_password
)


def pool_account(name: str) -> PoolAccount:
    pool = settings.account_pool
    password = settings.account_pool_password
    if pool is None or password is None:
        raise RuntimeError(
            "Set both SHOPLAB_ACCOUNT_POOL and SHOPLAB_ACCOUNT_POOL_PASSWORD",
        )
    # The pool's name starts every email: it keeps your accounts apart
    # from every other pool on the same shop
    return PoolAccount(
        f"{pool}.{name}@example.com",
        password.get_secret_value(),
    )


# A worker's number, from its name: gw0 is 0, gw3 is 3. A run with no
# workers is called master, and has one worker's accounts: number 0.
# The number takes the place of Playwright's parallelIndex.
def worker_number(worker: str) -> int:
    if worker == "master":
        return 0
    return int(worker.removeprefix("gw"))


# The account of one role that belongs to one worker
def worker_account(number: int, role: Role) -> PoolAccount:
    return pool_account(f"worker-{number}.{role}")


# The shared customer's account: one for the whole run, only read
def shared_account() -> PoolAccount:
    return pool_account("shared")


# Every account of a pool for this many workers: the shared account
# first, then one account of each role for each worker
def pool_accounts(workers: int) -> list[PoolAccount]:
    accounts = [shared_account()]
    for number in range(workers):
        for role in ROLES:
            accounts.append(worker_account(number, role))
    return accounts
