from playwright.sync_api import APIResponse

from shoplab_suite.api.shop_model import ShopModel


# The body of every error the shop's API sends: a code for programs, a
# message for people, and the fields a form got wrong, if any
class ApiError(ShopModel):
    code: str
    message: str
    fields: dict[str, str] | None = None


class ErrorBody(ShopModel):
    error: ApiError


# Reads the error out of a response, and checks its shape
def read_error(response: APIResponse) -> ApiError:
    return ErrorBody.model_validate_json(response.body()).error
