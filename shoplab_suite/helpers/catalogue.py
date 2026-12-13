import allure
from playwright.sync_api import APIRequestContext

from shoplab_suite.api.expect_status import expect_status
from shoplab_suite.api.products_api import (
    ListedProduct,
    ProductsApi,
    read_product_list,
)

# The categories this worker has read, each with its products. The
# catalogue does not change while the suite runs, so a worker reads a
# category once and keeps it: one request, not one in every test.
# Every test of the worker gets the same list, so the list is a tuple:
# a test that sorts it or changes it fails mypy (lesson A2.8).
_categories: dict[str, tuple[ListedProduct, ...]] = {}


# The products of one category, as the products API lists them
def products_in(
    api_request: APIRequestContext,
    category: str,
) -> tuple[ListedProduct, ...]:
    kept = _categories.get(category)
    if kept is not None:
        return kept
    with allure.step(f"read the {category} products"):
        response = ProductsApi(api_request).search_in(category, "")
        expect_status(response, 200)
        products = tuple(read_product_list(response).products)
        _categories[category] = products
        return products
