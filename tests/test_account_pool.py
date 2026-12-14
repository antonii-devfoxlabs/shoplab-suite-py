import pytest
from pydantic import SecretStr

from shoplab_suite.helpers.account_pool import shared_account, worker_account
from shoplab_suite.settings import settings

# Two suites test one shop (lesson A2.16). With the same pool name, the
# TypeScript suite signs worker 0 in to ana-k7.worker-0.customer: this
# suite's emails must never be one of its emails. These tests open no
# browser.


@pytest.fixture
def pool_ana_k7(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "account_pool", "ana-k7")
    monkeypatch.setattr(
        settings, "account_pool_password", SecretStr("an invented one")
    )


@pytest.mark.usefixtures("pool_ana_k7")
def test_a_worker_account_is_not_the_typescript_suites() -> None:
    account = worker_account(0, "customer")
    assert account.email == "ana-k7.py.worker-0.customer@example.com"


@pytest.mark.usefixtures("pool_ana_k7")
def test_the_shared_account_is_not_the_typescript_suites() -> None:
    assert shared_account().email == "ana-k7.py.shared@example.com"
