import math
from random import Random

import pytest
from playwright.sync_api import APIRequestContext

# Every test in this file checks story SL-3, the catalogue
pytestmark = pytest.mark.sl3


def test_a_page_holds_five_products_the_last_page_the_rest(
    api_request: APIRequestContext,
    random: Random,
) -> None:
    # Arrange: one page, picked by the fixture's seed. Over many runs,
    # every page of the catalogue gets its turn, the last one too.
    first_page = api_request.get("/api/v1/products?page=1&limit=5")
    total = first_page.json()["total"]
    page = random.randint(1, math.ceil(total / 5))
    # The products left for this page: five, or fewer on the last page
    expected = min(5, total - (page - 1) * 5)

    # Act
    response = api_request.get(f"/api/v1/products?page={page}&limit=5")

    # Assert
    assert response.status == 200
    assert len(response.json()["products"]) == expected
