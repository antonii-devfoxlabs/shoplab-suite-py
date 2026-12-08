import pytest
from playwright.sync_api import Page

from components.site_header import SiteHeader
from pages.catalogue_page import CataloguePage
from pages.product_page import ProductPage

# The fixtures every test of the shop's pages can ask for, as
# fixtures/shop.ts in the TypeScript suite (lesson 8.4). They live in
# tests/ui, so the API tests do not see them.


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
