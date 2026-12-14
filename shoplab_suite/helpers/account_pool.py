from dataclasses import dataclass
from typing import Literal

from shoplab_suite.settings import settings

# The account pool: accounts signed up once, through the API, by the
# account_pool fixture in tests/conftest.py. Each worker signs in to
# accounts of its own, so two tests that run at the same time never
# share one, and CI signs nobody up (lessons 2.4.3 and A2.7).

# What an account is for in a test. A worker has one of each.
Role = Literal["customer", "second-customer"]
ROLES: list[Role] = ["customer", "second-customer"]


# This suite's part of every pool email. shoplab-suite's emails have
# none: ana-k7.worker-0.customer there, ana-k7.py.worker-0.customer here
SUITE = "py"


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
    # from every other pool on the same shop. SUITE comes next, so the
    # TypeScript suite and this one never sign in to one account, even
    # when both read the same pool name (lesson A2.16)
    return PoolAccount(
        f"{pool}.{SUITE}.{name}@example.com",
        password.get_secret_value(),
    )


# A worker's number, from its name: gw0 is 0, gw3 is 3. A run with no
# workers is called master, and has one worker's accounts: number 0.
# The number takes the place of Playwright's parallelIndex.
def worker_number(worker: str) -> int:
    if worker == "master":
        return 0
    return int(worker.removeprefix("gw"))


# The account of one role that belongs to one worker. Every shard numbers
# its workers from gw0, so a sharded run puts the shard's number in the
# name too: two machines never share an account (lessons 2.7.3 and
# A2.14). shard is 1 for the first shard, None for a run with no shards.
def worker_account(
    number: int,
    role: Role,
    shard: int | None = None,
) -> PoolAccount:
    worker = f"worker-{number}"
    owner = f"shard-{shard}.{worker}" if shard else worker
    return pool_account(f"{owner}.{role}")


# The shared customer's account: one for the whole run, only read
def shared_account() -> PoolAccount:
    return pool_account("shared")


# Every account of a pool for this many workers: the shared account
# first, then one account of each role for each worker of the shard
def pool_accounts(
    workers: int,
    shard: int | None = None,
) -> list[PoolAccount]:
    accounts = [shared_account()]
    for number in range(workers):
        for role in ROLES:
            accounts.append(worker_account(number, role, shard))
    return accounts
