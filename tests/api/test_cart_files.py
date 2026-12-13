from pathlib import Path

import pytest
from playwright.sync_api import APIRequestContext, FilePayload

from shoplab_suite.api.cart_api import CartApi, read_cart
from shoplab_suite.api.expect_status import expect_status
from shoplab_suite.helpers.pdf_text import pdf_text
from shoplab_suite.settings import settings

# The services take a shopping list and hand back a quote
# (shoplab-services, SV-7 and SV-8). Build 1.0 on the web has neither,
# so there these tests are skipped.
pytestmark = pytest.mark.skipif(
    settings.env != "services",
    reason="needs the services' files: run with SHOPLAB_ENV=services",
)

TEST_DATA = Path(__file__).parent.parent.parent / "test-data"


# A shopping list made in the test, from the test's own lines: what it
# says is the point, so the test shows it. Each line is a product id
# and a quantity.
def shopping_list(lines: list[tuple[int, int]]) -> FilePayload:
    rows = [f"{product_id},{quantity}" for product_id, quantity in lines]
    return {
        "name": "shopping-list.csv",
        "mimeType": "text/csv",
        "buffer": "\n".join(["productId,quantity", *rows]).encode(),
    }


# A file a spreadsheet program saved, kept in test-data as it was saved:
# its bytes are the point, and nobody types them by hand
def saved_file(name: str) -> FilePayload:
    return {
        "name": name,
        "mimeType": "text/csv",
        "buffer": (TEST_DATA / name).read_bytes(),
    }


@pytest.mark.sv7
def test_a_shopping_list_fills_the_cart(
    api_request: APIRequestContext,
) -> None:
    # 3 Desk Mats (product 11) and 4 Cable Organizers (product 10)
    response = CartApi(api_request).upload_list(
        shopping_list([(11, 3), (10, 4)]),
    )

    expect_status(response, 201)
    cart = read_cart(response)
    # SV-7 promises no order of the lines, so sort them by a key of the
    # test's own choice before comparing (lesson 2.5.4)
    lines = sorted(cart.lines, key=lambda line: line.product_id)
    assert [(line.product_name, line.quantity) for line in lines] == [
        ("Cable Organizer", 4),
        ("Desk Mat", 3),
    ]


@pytest.mark.sv7
def test_a_list_saved_by_a_spreadsheet_fills_the_cart_too(
    api_request: APIRequestContext,
) -> None:
    saved_list = saved_file("office-list-from-a-spreadsheet.csv")

    response = CartApi(api_request).upload_list(saved_list)

    expect_status(response, 201)
    assert read_cart(response).item_count == 7


@pytest.mark.sv7
def test_a_list_over_100_kb_is_refused(
    api_request: APIRequestContext,
) -> None:
    # One byte over the limit, made here: a large file stays out of the
    # repository
    too_big: FilePayload = {
        "name": "too-big.csv",
        "mimeType": "text/csv",
        "buffer": bytes(100_001),
    }

    response = CartApi(api_request).upload_list(too_big)

    expect_status(response, 413)


@pytest.mark.sv8
def test_the_quote_lists_each_line_and_the_total(
    api_request: APIRequestContext,
    tmp_path: Path,
) -> None:
    # Arrange: the quote switched on for this cart, whatever the shop's
    # setting says, and two lines in the cart
    cart_api = CartApi(api_request)
    expect_status(cart_api.set_own_quote_download(True), 200)
    shopping_list_file = shopping_list([(11, 3), (10, 4)])
    expect_status(cart_api.upload_list(shopping_list_file), 201)

    # Act
    response = cart_api.quote()

    # Assert: a PDF file came, and it says what this cart holds. It is
    # saved in the test's own temporary folder, where no other test, on
    # this worker or another, writes (lesson A2.7)
    expect_status(response, 200)
    assert response.headers["content-type"] == "application/pdf"
    quote = tmp_path / "quote.pdf"
    quote.write_bytes(response.body())
    text = pdf_text(quote)
    assert "3 × Desk Mat, €22.00 each: €66.00" in text
    assert "4 × Cable Organizer, €9.99 each: €39.96" in text
    assert "Total: €105.96" in text
