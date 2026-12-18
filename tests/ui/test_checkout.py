"""Checkout up to the payment step.

The payment page asks for card details. The tests stop before it on purpose:
card numbers don't belong in a shared public test site, and the order review
already covers the business logic (address and totals).
"""
import pytest
from playwright.sync_api import expect

from src.pages.cart_page import rupees


@pytest.mark.smoke
def test_checkout_shows_address_and_correct_total(logged_in, products, cart, checkout, page):
    products.open()
    for name in ["Blue Top", "Men Tshirt"]:
        products.add_to_cart(name)
        products.continue_shopping()
    cart.open()
    lines = cart.lines()

    cart.click_and_wait(cart.checkout_button)

    expect(page).to_have_url("https://automationexercise.com/checkout")
    for box in (checkout.delivery_address, checkout.billing_address):
        expect(box).to_contain_text(f"{logged_in['first_name']} {logged_in['last_name']}")
        expect(box).to_contain_text(logged_in["address"])
        expect(box).to_contain_text(logged_in["city"])
        expect(box).to_contain_text(logged_in["country"])
        expect(box).to_contain_text(logged_in["mobile"])
    expect(checkout.rows).to_have_count(len(lines))
    assert rupees(checkout.grand_total.inner_text()) == sum(line.total for line in lines)
    expect(checkout.place_order).to_be_visible()


def test_cart_is_kept_after_logging_in(products, cart, login_page, account):
    products.open()
    products.add_to_cart("Blue Top")
    products.continue_shopping()

    login_page.open()
    login_page.login(account["email"], account["password"])
    cart.open()

    assert [line.name for line in cart.lines()] == ["Blue Top"]
