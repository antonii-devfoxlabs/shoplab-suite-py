import math
from random import Random

import pytest
from playwright.sync_api import APIRequestContext

from shoplab_suite.api.expect_status import expect_status
from shoplab_suite.api.products_api import ProductsApi, read_product_list

# Every test in this file checks story SL-3, the catalogue
pytestmark = pytest.mark.sl3


def test_a_page_of_five_products_holds_five_products(
    api_request: APIRequestContext,
    random: Random,
) -> None:
    # Arrange: one page, picked by the fixture's seed. Over many runs,
    # every page of the catalogue gets its turn.
    products_api = ProductsApi(api_request)
    first_page = products_api.page(1, 5)
    total = read_product_list(first_page).total
    page = random.randint(1, math.ceil(total / 5))

    # Act
    response = products_api.page(page, 5)

    # Assert
    expect_status(response, 200)
    assert len(read_product_list(response).products) == 5
