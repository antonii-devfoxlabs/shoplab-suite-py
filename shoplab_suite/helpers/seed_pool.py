from dataclasses import dataclass

from playwright.sync_api import APIRequestContext

from shoplab_suite.api.accounts_api import AccountsApi, SignUpDetails
from shoplab_suite.api.expect_status import expect_status
from shoplab_suite.helpers.account_pool import pool_accounts


# What the seed did with one account of the pool
@dataclass
class SeededAccount:
    email: str
    signed_up: bool


# Makes the pool for this many workers, through the shop's API. It signs
# up only the accounts that are missing, so running it again signs
# nobody up and costs one sign-in per account.
def seed_account_pool(
    api_request: APIRequestContext,
    workers: int,
) -> list[SeededAccount]:
    accounts_api = AccountsApi(api_request)
    seeded = []
    for account in pool_accounts(workers):
        sign_in = accounts_api.sign_in(account.email, account.password)
        signed_up = sign_in.status != 200
        if signed_up:
            # Every account of the pool is Ana Lopez, with no orders
            sign_up = accounts_api.sign_up(
                SignUpDetails(
                    first_name="Ana",
                    last_name="Lopez",
                    email=account.email,
                    password=account.password,
                ),
            )
            expect_status(sign_up, 201)
        expect_status(accounts_api.sign_out(), 204)
        seeded.append(SeededAccount(account.email, signed_up))
    return seeded
