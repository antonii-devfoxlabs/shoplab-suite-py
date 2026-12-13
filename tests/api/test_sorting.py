import pytest
from playwright.sync_api import APIRequestContext

from shoplab_suite.api.expect_status import expect_status
from shoplab_suite.api.products_api import (
    ListedProduct,
    ProductsApi,
    read_product_list,
)
from shoplab_suite.helpers.catalogue import products_in

# A sort changes the order of a list, never what is on it (SL-3)
pytestmark = pytest.mark.sl3


def by_number(product: ListedProduct) -> int:
    return product.id


def test_sorting_by_name_keeps_the_same_stationery_products(
    api_request: APIRequestContext,
) -> None:
    # Arrange: the Stationery products, as the shop lists them
    stationery = products_in(api_request, "stationery")

    # Act
    response = ProductsApi(api_request).sorted_in("stationery", "name-asc")

    # Assert: the same products. Both lists are put in one order, by
    # number, so only what is on them is compared. sorted() makes new
    # lists, and leaves the worker's kept list as it is.
    expect_status(response, 200)
    listed = read_product_list(response).products
    assert sorted(listed, key=by_number) == sorted(stationery, key=by_number)
