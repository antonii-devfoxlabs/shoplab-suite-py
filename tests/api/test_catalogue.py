from playwright.sync_api import APIRequestContext


def test_searching_for_desk_finds_the_three_desk_products(
    api_request: APIRequestContext,
) -> None:
    # Act
    response = api_request.get("/api/v1/products?search=Desk")

    # Assert
    assert response.status == 200
    body = response.json()
    assert body["total"] == 3
    assert body["products"][0]["name"] == "Desk Clock"
