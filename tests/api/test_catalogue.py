import pytest
from playwright.sync_api import APIRequestContext

from shoplab_suite.api.expect_status import expect_status
from shoplab_suite.api.products_api import ProductsApi, read_product_list

# Every test in this file checks story SL-3, the catalogue. Each check
# reads a promise of SL-3, never what the catalogue happens to hold
# today: a new product is not a defect (lesson 2.5.7).
pytestmark = pytest.mark.sl3


@pytest.mark.smoke
def test_searching_for_desk_finds_only_products_with_desk_in_the_name(
    api_request: APIRequestContext,
    subtests: pytest.Subtests,
) -> None:
    # Act
    response = ProductsApi(api_request).search("Desk")

    # Assert: a product we know is there, and none without the word. Each
    # name is checked in a subtest of its own, so one red lists every
    # name that misses it (lesson A2.6).
    expect_status(response, 200)
    found = read_product_list(response)
    names = [product.name for product in found.products]
    assert "Desk Mat" in names
    for name in names:
        with subtests.test(name=name):
            assert "desk" in name.lower(), f"{name} has no Desk in its name"


def test_search_results_come_in_name_order_a_to_z(
    api_request: APIRequestContext,
) -> None:
    # Act
    response = ProductsApi(api_request).search("Desk")

    # Assert: the order SL-3 promises, whatever the names are
    expect_status(response, 200)
    found = read_product_list(response)
    names = [product.name for product in found.products]
    assert names == sorted(names), "the results are not in name order"
