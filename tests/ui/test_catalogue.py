import pytest
from playwright.sync_api import Page, Route, expect


@pytest.mark.sl3
class TestCategoryList:
    def test_choosing_a_category_shows_it_in_the_heading(
        self,
        page: Page,
    ) -> None:
        # Arrange
        page.goto("/catalogue")

        # Act
        page.get_by_label("Category").select_option("Travel")

        # Assert
        expect(page.get_by_role("heading", level=1)).to_have_text("Travel")

    def test_choosing_travel_shows_7_products(self, page: Page) -> None:
        # Arrange
        page.goto("/catalogue")

        # Act
        page.get_by_label("Category").select_option("Travel")

        # Assert
        expect(page.get_by_role("listitem")).to_have_count(7)

    def test_choosing_kitchen_puts_it_in_the_address(
        self,
        page: Page,
    ) -> None:
        # Arrange
        page.goto("/catalogue")

        # Act
        page.get_by_label("Category").select_option("Kitchen")

        # Assert
        expect(page).to_have_url("/catalogue?category=kitchen")


@pytest.mark.sl3
class TestPagesOfResults:
    def test_opening_page_2_puts_it_in_the_address(self, page: Page) -> None:
        # Arrange
        page.goto("/catalogue")

        # Act
        page.get_by_role("link", name="2", exact=True).click()

        # Assert
        expect(page).to_have_url("/catalogue?page=2")


@pytest.mark.sl3
class TestProductCards:
    @pytest.mark.smoke
    def test_opening_cable_organizer_shows_its_page(self, page: Page) -> None:
        # Arrange
        page.goto("/catalogue")

        # Act
        (
            page.get_by_role("listitem")
            .filter(has_text="Cable Organizer")
            .get_by_role("link")
            .click()
        )

        # Assert: on the product page
        heading = page.get_by_role("heading", level=1)
        expect(heading).to_have_text("Cable Organizer")

    def test_opening_cable_organizer_shows_its_price(
        self,
        page: Page,
    ) -> None:
        # Arrange
        page.goto("/catalogue")

        # Act
        (
            page.get_by_role("listitem")
            .filter(has_text="Cable Organizer")
            .get_by_role("link")
            .click()
        )

        # Assert: on the product page
        expect(page.get_by_test_id("product-price")).to_have_text("€9.99")


@pytest.mark.sl3
class TestSearch:
    def test_searching_for_desk_shows_the_three_desk_products(
        self,
        page: Page,
    ) -> None:
        # Arrange
        page.goto("/catalogue")

        # Act
        page.get_by_label("Search by name").fill("Desk")
        page.get_by_role("button", name="Search").click()

        # Assert
        products = page.get_by_role("listitem")
        expect(products).to_have_count(3)
        expect(products.filter(has_text="Desk Clock")).to_be_visible()

    def test_searching_for_teapot_shows_no_products(self, page: Page) -> None:
        # Arrange
        page.goto("/catalogue")

        # Act
        page.get_by_label("Search by name").fill("Teapot")
        page.get_by_role("button", name="Search").click()

        # Assert
        expect(page.get_by_text("No products match")).to_be_visible()
        expect(page.get_by_role("listitem")).to_have_count(0)

    def test_a_second_search_replaces_the_first_one(self, page: Page) -> None:
        # Arrange: a first search, and its result on the page
        page.goto("/catalogue")
        search_box = page.get_by_label("Search by name")
        search_button = page.get_by_role("button", name="Search")
        search_box.fill("Teapot")
        search_button.click()
        expect(page.get_by_text("No products match")).to_be_visible()

        # Act: select the first words and type over them, as a shopper does:
        # Ctrl + A on Windows and Linux, Cmd + A on a Mac (lesson 10.3)
        search_box.press("ControlOrMeta+A")
        search_box.press_sequentially("Desk")
        search_button.click()

        # Assert
        expect(page.get_by_role("listitem")).to_have_count(3)


class TestWhenTheShopFails:
    def test_a_catalogue_that_cannot_load_says_so(self, page: Page) -> None:
        # Arrange: answer the page's request for products with a 500
        page.route(
            "**/api/v1/products?*",
            lambda route: route.fulfill(status=500),
        )

        # Act
        page.goto("/catalogue")

        # Assert
        expect(
            page.get_by_text("Something went wrong. Please try again.")
        ).to_be_visible()
        expect(page.get_by_role("listitem")).to_have_count(0)

    def test_a_slow_catalogue_says_it_is_loading(self, page: Page) -> None:
        # Arrange: hold the shop's answer until the test lets it through
        answer_allowed = False

        def hold_the_answer(route: Route) -> None:
            while not answer_allowed:
                page.wait_for_timeout(50)
            route.continue_()

        page.route("**/api/v1/products?*", hold_the_answer)

        # Act
        page.goto("/catalogue")

        # Assert
        expect(page.get_by_text("Loading the catalogue…")).to_be_visible()
        answer_allowed = True
        expect(page.get_by_role("listitem")).to_have_count(12)
        expect(page.get_by_text("Loading the catalogue…")).to_be_hidden()
