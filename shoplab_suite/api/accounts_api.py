from playwright.sync_api import APIRequestContext, APIResponse

from shoplab_suite.api.shop_model import ShopRequest


# What the shop needs to sign up a new customer
class SignUpDetails(ShopRequest):
    first_name: str
    last_name: str
    email: str
    password: str


# The accounts API: sign up, sign in, sign out. Each method sends one
# request and hands back the response; the test checks its status. The
# shop keeps the customer signed in on the request that sent it.
class AccountsApi:
    def __init__(self, request: APIRequestContext) -> None:
        self.request = request

    def sign_up(self, customer: SignUpDetails) -> APIResponse:
        return self.request.post(
            "/api/v1/auth/sign-up",
            data=customer.model_dump(by_alias=True),
        )

    def sign_in(self, email: str, password: str) -> APIResponse:
        return self.request.post(
            "/api/v1/auth/sign-in",
            data={"email": email, "password": password},
        )

    def sign_out(self) -> APIResponse:
        return self.request.post("/api/v1/auth/sign-out")
