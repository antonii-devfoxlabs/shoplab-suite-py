import pytest
from playwright.sync_api import APIRequestContext, Page

from shoplab_suite.components.site_header import SiteHeader
from shoplab_suite.pages.catalogue_page import CataloguePage
from shoplab_suite.pages.product_page import ProductPage

# The fixtures of the tests of the shop's pages, as fixtures/pages.ts
# and fixtures/shop.ts in the TypeScript suite (lessons 8.4 and 2.2.6).
# They live in tests/ui, so the API tests do not see them.


# The catalogue page, already open
@pytest.fixture
def catalogue(page: Page) -> CataloguePage:
    catalogue_page = CataloguePage(page)
    catalogue_page.goto()
    return catalogue_page


# The product page, not yet open: the test says which product
@pytest.fixture
def product_page(page: Page) -> ProductPage:
    return ProductPage(page)


# The header of whatever page the test opens
@pytest.fixture
def header(page: Page) -> SiteHeader:
    return SiteHeader(page)


# A page test's customer signs up on the page's own request, which
# shares the page's cookies, so the page is signed in too. This fixture
# has the name of the one in tests/conftest.py: for a test in this
# folder, pytest takes this one.
@pytest.fixture
def customer_request(page: Page) -> APIRequestContext:
    return page.request
