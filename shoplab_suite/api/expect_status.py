from urllib.parse import urlparse

import pytest
from playwright.sync_api import APIResponse, Response
from pydantic import ValidationError

from shoplab_suite.api.api_error import ErrorBody


# The shop's reason for a refusal, in its own words: the error's message
# and code, and each field it refused
def shops_reason(response: APIResponse | Response) -> str:
    # A body that is not the shop's error, such as a page that says 404,
    # holds no reason. The status must still reach the red, so the error
    # is caught here, never passed on.
    try:
        error = ErrorBody.model_validate_json(response.body()).error
    except ValidationError:
        return "The response holds no error from the shop."
    field_lines = [
        f"\n  {field}: {problem}"
        for field, problem in (error.fields or {}).items()
    ]
    reason = f"The shop said: {error.message} ({error.code})"
    return reason + "".join(field_lines)


# The suite's status check, as toHaveStatus in the TypeScript suite's
# api/expect.ts. Playwright for Python cannot add a check to expect, so
# this is a helper assertion: a function that fails the test with a
# message of its own (lesson A2.6).
def expect_status(response: APIResponse | Response, expected: int) -> None:
    # pytest leaves this function out of the red, which then points at
    # the line that called it
    __tracebackhide__ = True
    if response.status != expected:
        path = urlparse(response.url).path
        pytest.fail(
            f"{path} responded with {response.status}; the test expected "
            f"{expected}.\n{shops_reason(response)}",
        )
