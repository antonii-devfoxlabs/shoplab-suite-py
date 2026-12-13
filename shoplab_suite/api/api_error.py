from playwright.sync_api import APIResponse

from shoplab_suite.api.shop_model import ShopModel


# The body of every error the shop's API sends: a code for programs, and
# the fields a form got wrong, if any. The shop also sends a message for
# people, which no test reads yet.
class ApiError(ShopModel):
    code: str
    fields: dict[str, str] | None = None


class ErrorBody(ShopModel):
    error: ApiError


# Reads the error out of a response, and checks its shape
def read_error(response: APIResponse) -> ApiError:
    return ErrorBody.model_validate_json(response.body()).error
