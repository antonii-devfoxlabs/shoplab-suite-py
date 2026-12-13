from playwright.sync_api import Locator, Page

from shoplab_suite.components.site_header import SiteHeader


# The catalogue page: where its parts are, and what a shopper does there.
# It finds and it acts. It checks nothing: every check stays in the test.
class CataloguePage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.heading = page.get_by_role("heading", level=1)
        self.category = page.get_by_label("Category")
        self.search_box = page.get_by_label("Search by name")
        self.search_button = page.get_by_role("button", name="Search")
        self.products = page.get_by_role("listitem")
        self.header = SiteHeader(page)

    def goto(self) -> None:
        self.page.goto("/catalogue")

    # One product's card, found by the product's name
    def product(self, name: str) -> Locator:
        return self.products.filter(has_text=name)

    # The link on that card, which opens the product's own page
    def product_link(self, name: str) -> Locator:
        return self.product(name).get_by_role("link")

    def choose_category(self, name: str) -> None:
        self.category.select_option(name)

    def search(self, text: str) -> None:
        self.search_box.fill(text)
        self.search_button.click()

    def open_results_page(self, page_number: int) -> None:
        self.page.get_by_role(
            "link",
            name=f"{page_number}",
            exact=True,
        ).click()

    def open_product(self, name: str) -> None:
        self.product_link(name).click()

    def add_to_cart(self, name: str) -> None:
        self.product(name).get_by_role("button", name="Add to Cart").click()
