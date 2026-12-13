import pytest
from playwright.sync_api import APIRequestContext, Page, Route, expect

from shoplab_suite.helpers.catalogue import products_in
from shoplab_suite.pages.catalogue_page import CataloguePage
from shoplab_suite.pages.product_page import ProductPage


@pytest.mark.sl3
class TestCategoryList:
    def test_choosing_a_category_shows_it_in_the_heading(
        self,
        catalogue: CataloguePage,
    ) -> None:
        # Act
        catalogue.choose_category("Travel")

        # Assert
        expect(catalogue.heading).to_have_text("Travel")

    def test_choosing_travel_shows_7_products(
        self,
        catalogue: CataloguePage,
    ) -> None:
        # Act
        catalogue.choose_category("Travel")

        # Assert
        expect(catalogue.products).to_have_count(7)

    def test_choosing_kitchen_puts_it_in_the_address(
        self,
        catalogue: CataloguePage,
        page: Page,
    ) -> None:
        # Act
        catalogue.choose_category("Kitchen")

        # Assert
        expect(page).to_have_url("/catalogue?category=kitchen")

    def test_choosing_stationery_lists_its_products_in_the_shops_order(
        self,
        catalogue: CataloguePage,
        api_request: APIRequestContext,
    ) -> None:
        # Arrange: the Stationery products, as the products API lists them
        stationery = products_in(api_request, "stationery")

        # Act
        catalogue.choose_category("Stationery")

        # Assert: the page lists the same products, in the same order
        expect(catalogue.products).to_contain_text(
            [product.name for product in stationery],
        )


@pytest.mark.sl3
class TestPagesOfResults:
    def test_opening_page_2_puts_it_in_the_address(
        self,
        catalogue: CataloguePage,
        page: Page,
    ) -> None:
        # Act
        catalogue.open_results_page(2)

        # Assert
        expect(page).to_have_url("/catalogue?page=2")


@pytest.mark.sl3
class TestProductCards:
    @pytest.mark.smoke
    def test_opening_cable_organizer_shows_its_page(
        self,
        catalogue: CataloguePage,
        product_page: ProductPage,
    ) -> None:
        # Act
        catalogue.open_product("Cable Organizer")

        # Assert: on the product page
        expect(product_page.heading).to_have_text("Cable Organizer")

    def test_opening_cable_organizer_shows_its_price(
        self,
        catalogue: CataloguePage,
        product_page: ProductPage,
    ) -> None:
        # Act
        catalogue.open_product("Cable Organizer")

        # Assert: on the product page
        expect(product_page.price).to_have_text("€9.99")


@pytest.mark.sl3
class TestSearch:
    def test_searching_for_desk_shows_the_three_desk_products(
        self,
        catalogue: CataloguePage,
    ) -> None:
        # Act
        catalogue.search("Desk")

        # Assert
        expect(catalogue.products).to_have_count(3)
        expect(catalogue.product("Desk Clock")).to_be_visible()

    def test_searching_for_teapot_shows_no_products(
        self,
        catalogue: CataloguePage,
        page: Page,
    ) -> None:
        # Act
        catalogue.search("Teapot")

        # Assert
        expect(page.get_by_text("No products match")).to_be_visible()
        expect(catalogue.products).to_have_count(0)

    def test_a_second_search_replaces_the_first_one(
        self,
        catalogue: CataloguePage,
        page: Page,
    ) -> None:
        # Arrange: a first search, and its result on the page
        catalogue.search("Teapot")
        expect(page.get_by_text("No products match")).to_be_visible()

        # Act: select the first words and type over them, as a shopper does:
        # Ctrl + A on Windows and Linux, Cmd + A on a Mac (lesson 10.5)
        catalogue.search_box.press("ControlOrMeta+A")
        catalogue.search_box.press_sequentially("Desk")
        catalogue.search_button.click()

        # Assert
        expect(catalogue.products).to_have_count(3)


class TestWhenTheShopFails:
    def test_a_catalogue_that_cannot_load_says_so(self, page: Page) -> None:
        # Arrange: answer the page's request for products with a 500
        page.route(
            "**/api/v1/products?*",
            lambda route: route.fulfill(status=500),
        )
        catalogue = CataloguePage(page)

        # Act
        catalogue.goto()

        # Assert
        expect(
            page.get_by_text("Something went wrong. Please try again.")
        ).to_be_visible()
        expect(catalogue.products).to_have_count(0)

    def test_a_slow_catalogue_says_it_is_loading(self, page: Page) -> None:
        # Arrange: hold the shop's answer until the test lets it through
        answer_allowed = False

        def hold_the_answer(route: Route) -> None:
            while not answer_allowed:
                page.wait_for_timeout(50)
            route.continue_()

        page.route("**/api/v1/products?*", hold_the_answer)
        catalogue = CataloguePage(page)

        # Act
        catalogue.goto()

        # Assert
        expect(page.get_by_text("Loading the catalogue…")).to_be_visible()
        answer_allowed = True
        expect(catalogue.products).to_have_count(12)
        expect(page.get_by_text("Loading the catalogue…")).to_be_hidden()
