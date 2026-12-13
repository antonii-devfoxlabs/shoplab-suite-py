import uuid

import pytest
from playwright.sync_api import APIRequestContext

from shoplab_suite.api.accounts_api import AccountsApi
from shoplab_suite.api.api_error import read_error
from shoplab_suite.api.expect_status import expect_status
from shoplab_suite.api.orders_api import (
    OrderRequest,
    OrdersApi,
    read_order,
    read_orders,
)
from shoplab_suite.helpers.cart import add_to_cart
from shoplab_suite.helpers.customers import (
    Customer,
    sign_in_own_customer,
    sign_up_customer,
)


# Valid, invented checkout details, with a new idempotency key on every
# call. A test passes only the fields it is about, by their snake_case
# names. mypy checks the names below; the model refuses a change whose
# name it does not have.
def checkout_details(**changes: str) -> OrderRequest:
    details = OrderRequest(
        delivery_method="courier",
        full_name="Ana Lopez",
        phone="+44 20 7946 0000",
        address_line="1 Test Street",
        city="London",
        postcode="SW1A1AA",
        idempotency_key=f"order-{uuid.uuid4()}",
    )
    return OrderRequest.model_validate({**details.model_dump(), **changes})


@pytest.mark.sl8
class TestOrdersApi:
    def test_a_new_customer_has_no_orders_yet(
        self,
        api_request: APIRequestContext,
    ) -> None:
        # Arrange: only a new customer has no orders, so this test signs
        # one up even when there is an account pool
        sign_up_customer(api_request)

        # Act
        response = OrdersApi(api_request).list()

        # Assert
        expect_status(response, 200)
        assert read_orders(response) == []

    def test_a_customer_who_signs_in_again_can_read_the_orders(
        self,
        customer: Customer,
    ) -> None:
        # Arrange
        accounts_api = AccountsApi(customer.request)
        accounts_api.sign_out()

        # Act
        sign_in = accounts_api.sign_in(customer.email, customer.password)

        # Assert
        expect_status(sign_in, 200)
        response = OrdersApi(customer.request).list()
        expect_status(response, 200)

    def test_a_placed_order_can_be_read_back(
        self,
        customer: Customer,
    ) -> None:
        # Arrange
        orders_api = OrdersApi(customer.request)
        add_to_cart(customer.request, 11)

        # Act
        placed = orders_api.place(checkout_details())

        # Assert
        expect_status(placed, 201)
        order_id = read_order(placed).id
        read = orders_api.read(order_id)
        expect_status(read, 200)
        order = read_order(read)
        assert order.id == order_id
        assert order.status == "processing"
        assert len(order.lines) == 1
        assert order.lines[0].product_name == "Desk Mat"
        assert order.lines[0].quantity == 1

    def test_cancelling_a_new_order_marks_it_cancelled(
        self,
        customer: Customer,
    ) -> None:
        # Arrange
        orders_api = OrdersApi(customer.request)
        add_to_cart(customer.request, 11)
        placed = orders_api.place(checkout_details())
        expect_status(placed, 201)
        order_id = read_order(placed).id

        # Act
        response = orders_api.cancel(order_id)

        # Assert
        expect_status(response, 200)
        order = read_order(response)
        assert order.status == "cancelled"
        assert order.can_cancel is False
        read = orders_api.read(order_id)
        expect_status(read, 200)
        assert read_order(read).status == "cancelled"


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
        placed = OrdersApi(customer.request).place(
            checkout_details(phone=phone),
        )

        # Assert
        expect_status(placed, 201)
        assert read_order(placed).phone == phone

    @pytest.mark.parametrize("phone", REFUSED_PHONES)
    def test_refuses(self, customer: Customer, phone: str) -> None:
        # Arrange: the account may hold orders of earlier tests, so count
        # them first. The Desk Mat stays in the cart after the test: the
        # next test's customer fixture places it and cancels the order.
        orders_api = OrdersApi(customer.request)
        add_to_cart(customer.request, 11)
        before = orders_api.list()
        expect_status(before, 200)
        orders_before = read_orders(before)

        # Act
        placed = orders_api.place(checkout_details(phone=phone))

        # Assert
        expect_status(placed, 400)
        error = read_error(placed)
        assert error.code == "validation_failed"
        assert error.fields is not None
        assert list(error.fields) == ["phone"]
        orders = orders_api.list()
        expect_status(orders, 200)
        assert len(read_orders(orders)) == len(orders_before)


@pytest.mark.sl8
class TestWhatTheOrdersApiRefuses:
    def test_another_customer_cannot_cancel_the_order(
        self,
        api_request: APIRequestContext,
        shard: int | None,
    ) -> None:
        # Arrange: two accounts with two roles. Ana places an order, then
        # the second customer signs in on the same request context
        orders_api = OrdersApi(api_request)
        ana = sign_in_own_customer(api_request, "customer", shard)
        add_to_cart(api_request, 11)
        placed = orders_api.place(checkout_details())
        expect_status(placed, 201)
        order_id = read_order(placed).id
        sign_in_own_customer(api_request, "second-customer", shard)

        # Act
        response = orders_api.cancel(order_id)

        # Assert
        expect_status(response, 404)
        assert read_error(response).code == "not_found"
        sign_in = AccountsApi(api_request).sign_in(ana.email, ana.password)
        expect_status(sign_in, 200)
        read = orders_api.read(order_id)
        expect_status(read, 200)
        assert read_order(read).status == "processing"

        # Clean up
        cancelled = orders_api.cancel(order_id)
        expect_status(cancelled, 200)
