import uuid
from collections.abc import Iterator
from dataclasses import dataclass

import pytest
from playwright.sync_api import APIRequestContext, APIResponse

from helpers.cart import add_to_cart
from helpers.customers import (
    CUSTOMER_PASSWORD,
    cancel_open_orders,
    sign_up_customer,
)


# Valid, invented checkout details, with a new idempotency key on every
# call. A test passes only the fields it is about.
def checkout_details(**changes: str) -> dict[str, str]:
    return {
        "deliveryMethod": "courier",
        "fullName": "Ana Lopez",
        "phone": "+44 20 7946 0000",
        "addressLine": "1 Test Street",
        "city": "London",
        "postcode": "SW1A1AA",
        "idempotencyKey": f"order-{uuid.uuid4()}",
        **changes,
    }


# Places an order for what is in the cart, with the details given
def place_order(
    api_request: APIRequestContext,
    details: dict[str, str],
) -> APIResponse:
    return api_request.post("/api/v1/orders", data=details)


# A new customer, signed in: their email, and the request context that
# is signed in as them
@dataclass
class Customer:
    email: str
    request: APIRequestContext


@pytest.fixture
def customer(api_request: APIRequestContext) -> Iterator[Customer]:
    # Setup: a new customer, signed in, with no orders
    email = sign_up_customer(api_request)

    # The test runs here
    yield Customer(email, api_request)

    # Teardown: cancel every order the test left open
    cancel_open_orders(api_request)


@pytest.mark.sl8
class TestOrdersApi:
    def test_a_new_customer_has_no_orders_yet(
        self,
        customer: Customer,
    ) -> None:
        # Act
        response = customer.request.get("/api/v1/orders")

        # Assert
        assert response.status == 200
        assert response.json()["orders"] == []

    def test_a_customer_who_signs_in_again_can_read_the_orders(
        self,
        customer: Customer,
    ) -> None:
        # Arrange
        customer.request.post("/api/v1/auth/sign-out")

        # Act
        sign_in = customer.request.post(
            "/api/v1/auth/sign-in",
            data={"email": customer.email, "password": CUSTOMER_PASSWORD},
        )

        # Assert
        assert sign_in.status == 200
        response = customer.request.get("/api/v1/orders")
        assert response.status == 200

    def test_a_placed_order_can_be_read_back(
        self,
        customer: Customer,
    ) -> None:
        # Arrange
        add_to_cart(customer.request, 11)

        # Act
        placed = place_order(customer.request, checkout_details())

        # Assert
        assert placed.status == 201
        order_id = placed.json()["order"]["id"]
        read = customer.request.get(f"/api/v1/orders/{order_id}")
        assert read.status == 200
        order = read.json()["order"]
        assert order["id"] == order_id
        assert order["status"] == "processing"
        assert len(order["lines"]) == 1
        assert order["lines"][0]["productName"] == "Desk Mat"
        assert order["lines"][0]["quantity"] == 1

    def test_cancelling_a_new_order_marks_it_cancelled(
        self,
        customer: Customer,
    ) -> None:
        # Arrange
        add_to_cart(customer.request, 11)
        placed = place_order(customer.request, checkout_details())
        assert placed.status == 201
        order_id = placed.json()["order"]["id"]

        # Act
        response = customer.request.post(f"/api/v1/orders/{order_id}/cancel")

        # Assert
        assert response.status == 200
        order = response.json()["order"]
        assert order["status"] == "cancelled"
        assert order["canCancel"] is False
        read = customer.request.get(f"/api/v1/orders/{order_id}")
        assert read.status == 200
        assert read.json()["order"]["status"] == "cancelled"


# The phone rule of SL-7: 7 to 15 digits; spaces and + ( ) - are
# allowed. One value from each class, and the values at its edges. Each
# case has an id that says why it is there; pytest puts it in the name.
ACCEPTED_PHONES = [
    pytest.param("1234567", id="7 digits, the fewest"),
    pytest.param("123456789012345", id="15 digits, the most"),
    pytest.param("+44 20 7946 0000", id="spaces and a plus sign"),
]

REFUSED_PHONES = [
    pytest.param("123456", id="6 digits, one too few"),
    pytest.param("1234567890123456", id="16 digits, one too many"),
    pytest.param("020.7946.0000", id="a dot, which is not allowed"),
    pytest.param("", id="an empty phone"),
]


@pytest.mark.sl7
class TestPhoneRuleAtCheckout:
    @pytest.mark.parametrize("phone", ACCEPTED_PHONES)
    def test_accepts(self, customer: Customer, phone: str) -> None:
        # Arrange
        add_to_cart(customer.request, 11)

        # Act
        placed = place_order(
            customer.request,
            checkout_details(phone=phone),
        )

        # Assert
        assert placed.status == 201
        assert placed.json()["order"]["phone"] == phone

    @pytest.mark.parametrize("phone", REFUSED_PHONES)
    def test_refuses(self, customer: Customer, phone: str) -> None:
        # Arrange
        item_id = add_to_cart(customer.request, 11)

        # Act
        placed = place_order(
            customer.request,
            checkout_details(phone=phone),
        )

        # Assert
        assert placed.status == 400
        error = placed.json()["error"]
        assert error["code"] == "validation_failed"
        assert list(error["fields"]) == ["phone"]
        assert isinstance(error["fields"]["phone"], str)
        orders = customer.request.get("/api/v1/orders")
        assert orders.status == 200
        assert orders.json()["orders"] == []

        # Clean up
        removed = customer.request.delete(f"/api/v1/cart/items/{item_id}")
        assert removed.status == 200


@pytest.mark.sl8
class TestWhatTheOrdersApiRefuses:
    def test_another_customer_cannot_cancel_the_order(
        self,
        api_request: APIRequestContext,
    ) -> None:
        # Arrange: Ana places an order, then a second customer signs up
        email = sign_up_customer(api_request)
        add_to_cart(api_request, 11)
        placed = place_order(api_request, checkout_details())
        assert placed.status == 201
        order_id = placed.json()["order"]["id"]
        sign_up_customer(api_request)

        # Act
        response = api_request.post(f"/api/v1/orders/{order_id}/cancel")

        # Assert
        assert response.status == 404
        assert response.json()["error"]["code"] == "not_found"
        sign_in = api_request.post(
            "/api/v1/auth/sign-in",
            data={"email": email, "password": CUSTOMER_PASSWORD},
        )
        assert sign_in.status == 200
        read = api_request.get(f"/api/v1/orders/{order_id}")
        assert read.status == 200
        assert read.json()["order"]["status"] == "processing"

        # Clean up
        cancelled = api_request.post(f"/api/v1/orders/{order_id}/cancel")
        assert cancelled.status == 200
