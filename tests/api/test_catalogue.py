import pytest
from playwright.sync_api import APIRequestContext

from shoplab_suite.api.products_api import ProductsApi, read_product_list

# Every test in this file checks story SL-3, the catalogue
pytestmark = pytest.mark.sl3


@pytest.mark.smoke
def test_searching_for_desk_finds_the_three_desk_products(
    api_request: APIRequestContext,
) -> None:
    # Act
    response = ProductsApi(api_request).search("Desk")

    # Assert
    assert response.status == 200
    found = read_product_list(response)
    assert found.total == 3
    assert found.products[0].name == "Desk Clock"
