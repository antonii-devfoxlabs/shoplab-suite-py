import pytest

# pytest explains a failed assert only in test files and conftest.py. Ask
# it to explain the asserts in these helpers too. This file runs before
# either of them is imported. A new helpers file goes on this list.
pytest.register_assert_rewrite("helpers.cart", "helpers.customers")
