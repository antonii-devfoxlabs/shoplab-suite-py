from typing import Any

import pytest


@pytest.fixture(scope="session")
def browser_context_args(
    browser_context_args: dict[str, Any],
) -> dict[str, Any]:
    # Every page in one language, whatever the computer speaks, as
    # locale: "en-US" in the TypeScript suite's config (lesson 4.8)
    return {**browser_context_args, "locale": "en-US"}
