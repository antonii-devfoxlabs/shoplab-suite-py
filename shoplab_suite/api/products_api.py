from playwright.sync_api import APIRequestContext, APIResponse

from shoplab_suite.api.shop_model import ShopModel


# One product of a list, as the products API sends it: the fields the
# suite reads
class ListedProduct(ShopModel):
    id: int
    name: str


# A page of products, and how many match on all pages together
class ProductList(ShopModel):
    products: list[ListedProduct]
    total: int


# Reads a page of products out of a response, and checks its shape
def read_product_list(response: APIResponse) -> ProductList:
    return ProductList.model_validate_json(response.body())


# The products API: its paths. It needs no sign-in. Each method hands
# back the response; the test checks its status.
class ProductsApi:
    def __init__(self, request: APIRequestContext) -> None:
        self.request = request

    def search(self, words: str) -> APIResponse:
        return self.request.get(
            "/api/v1/products",
            params={"search": words},
        )

    # The products of one category whose names hold the words; empty
    # words list the whole category
    def search_in(self, category: str, words: str) -> APIResponse:
        return self.request.get(
            "/api/v1/products",
            params={"search": words, "category": category},
        )

    # One page of the whole catalogue, with limit products a page
    def page(self, page: int, limit: int) -> APIResponse:
        return self.request.get(
            "/api/v1/products",
            params={"page": page, "limit": limit},
        )

    # The products of one category, in the order sort names, such as
    # name-asc
    def sorted_in(self, category: str, sort: str) -> APIResponse:
        return self.request.get(
            "/api/v1/products",
            params={"category": category, "sort": sort},
        )
