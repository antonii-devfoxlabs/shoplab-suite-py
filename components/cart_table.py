from playwright.sync_api import Locator, Page


# The cart's table: one row for each product in the cart.
# Every part is found inside the table, never on the whole page.
class CartTable:
    def __init__(self, page: Page) -> None:
        self.root = page.get_by_role("table")

    # The row of one product, found by the product's name
    def row(self, name: str) -> Locator:
        return self.root.get_by_role("row").filter(has_text=name)

    def change_quantity(self, name: str, quantity: int) -> None:
        self.row(name).get_by_role("spinbutton").fill(f"{quantity}")
        self.row(name).get_by_role("button", name="Update").click()

    def remove(self, name: str) -> None:
        self.row(name).get_by_role("button", name="Remove").click()
