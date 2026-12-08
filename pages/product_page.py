from playwright.sync_api import Page


# The product page: where its parts are, and what a shopper does there.
# It finds and it acts. It checks nothing: every check stays in the test.
class ProductPage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.heading = page.get_by_role("heading", level=1)
        self.price = page.get_by_test_id("product-price")
        self.quantity = page.get_by_label("Quantity")
        self.add_to_cart_button = page.get_by_role(
            "button", name="Add to Cart"
        )

    def goto(self, product_id: int) -> None:
        self.page.goto(f"/products/{product_id}")

    def add_to_cart(self, quantity: int) -> None:
        self.quantity.fill(f"{quantity}")
        self.add_to_cart_button.click()
