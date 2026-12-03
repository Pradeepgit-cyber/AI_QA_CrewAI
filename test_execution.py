import pytest
from shopping_cart import ShoppingCart


# TC-001: Add product to cart
def test_TC001_add_product():

    cart = ShoppingCart()
    cart.add_product("Laptop", 1)

    assert cart.cart["Laptop"] == 1


# TC-002: Add multiple unique products
def test_TC002_add_multiple_products():

    cart = ShoppingCart()

    cart.add_product("Laptop", 1)
    cart.add_product("Mouse", 1)

    assert cart.cart["Laptop"] == 1
    assert cart.cart["Mouse"] == 1
    assert len(cart.cart) == 2


# TC-003: Update product quantity
def test_TC003_update_quantity():

    cart = ShoppingCart()

    cart.add_product("Laptop", 1)
    cart.update_quantity("Laptop", 3)

    assert cart.cart["Laptop"] == 3


# TC-004: Checkout with products
def test_TC004_checkout_with_products():

    cart = ShoppingCart()

    cart.add_product("Laptop", 1)

    result = cart.checkout()

    assert result == "Checkout successful"


# TC-005: Prevent checkout with empty cart
def test_TC005_empty_cart_checkout():

    cart = ShoppingCart()

    result = cart.checkout()

    assert result == "Checkout not allowed: Cart is empty"


# TC-006: Unauthorized checkout
@pytest.mark.skip(
    reason="Guest-user checkout behavior requires Product Owner clarification"
)
def test_TC006_unauthorized_checkout():
    pass


# TC-007: Invalid quantity input
@pytest.mark.skip(
    reason="Exact invalid-quantity validation rules require clarification"
)
def test_TC007_invalid_quantity():
    pass


# TC-008: Minimum positive quantity
def test_TC008_minimum_quantity():

    cart = ShoppingCart()

    cart.add_product("Laptop", 2)
    cart.update_quantity("Laptop", 1)

    assert cart.cart["Laptop"] == 1


# TC-009: Quantity zero removes product
@pytest.mark.skip(
    reason="Quantity-zero removal behavior requires Product Owner clarification"
)
def test_TC009_quantity_zero():
    pass


# TC-010: Maximum quantity boundary
@pytest.mark.skip(
    reason="Maximum permitted quantity is not defined in the requirement"
)
def test_TC010_maximum_quantity():
    pass