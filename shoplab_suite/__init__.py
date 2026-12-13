import pytest

# pytest explains a failed assert only in test files and conftest.py. Ask
# it to explain the asserts in the helpers too. This file runs first,
# before any module of the package is imported, and the name covers
# every module in shoplab_suite/helpers (lesson A2.2).
pytest.register_assert_rewrite("shoplab_suite.helpers")
