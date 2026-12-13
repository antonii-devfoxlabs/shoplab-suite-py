from playwright.sync_api import Page


# The header at the top of every page: the shop's links and the cart badge.
# Every part is found inside the header, never on the whole page.
class SiteHeader:
    def __init__(self, page: Page) -> None:
        self.root = page.get_by_role("banner")
        self.catalogue_link = self.root.get_by_role("link", name="Catalogue")
        self.cart_link = self.root.get_by_role("link", name="Cart")
        self.cart_count = self.root.get_by_label("items in the cart")
        # Drawn only once the shop knows nobody is signed in, after the
        # page has loaded (lesson A2.15)
        self.sign_in_link = self.root.get_by_role("link", name="Sign In")

    def open_catalogue(self) -> None:
        self.catalogue_link.click()

    def open_cart(self) -> None:
        self.cart_link.click()
