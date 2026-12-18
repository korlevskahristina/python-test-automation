import pytest
from playwright.sync_api import expect


@pytest.mark.smoke
def test_add_product_to_cart(products, cart):
    products.open()
    products.add_to_cart("Blue Top")
    expect(products.added_modal).to_contain_text("Your product has been added to cart.")
    products.click_and_wait(products.view_cart_link)

    [line] = cart.lines()
    assert (line.name, line.price, line.quantity, line.total) == ("Blue Top", 500, 1, 500)


def test_adding_the_same_product_twice_increases_quantity(products, cart):
    products.open()
    products.add_to_cart("Blue Top")
    products.continue_shopping()
    products.add_to_cart("Blue Top")
    products.click_and_wait(products.view_cart_link)

    [line] = cart.lines()
    assert line.quantity == 2
    assert line.total == 2 * line.price


def test_several_products_each_with_correct_line_total(products, cart):
    products.open()
    for name in ["Blue Top", "Men Tshirt", "Sleeveless Dress"]:
        products.add_to_cart(name)
        products.continue_shopping()
    cart.open()

    lines = cart.lines()
    assert [l.name for l in lines] == ["Blue Top", "Men Tshirt", "Sleeveless Dress"]
    for line in lines:
        assert line.total == line.price * line.quantity


@pytest.mark.parametrize("quantity", [1, 4, 10])
def test_quantity_from_product_details(products, details, cart, quantity):
    products.open()
    products.open_details("Blue Top")
    details.add_quantity(quantity)
    details.click_and_wait(details.view_cart_link)

    [line] = cart.lines()
    assert (line.quantity, line.total) == (quantity, 500 * quantity)


def test_remove_product_from_cart(products, cart):
    products.open()
    products.add_to_cart("Blue Top")
    products.click_and_wait(products.view_cart_link)

    cart.remove("Blue Top")

    expect(cart.rows).to_have_count(0)
    expect(cart.empty_message).to_contain_text("Cart is empty!")


def test_checkout_requires_login(products, cart, page):
    products.open()
    products.add_to_cart("Blue Top")
    products.click_and_wait(products.view_cart_link)

    cart.checkout_button.click()

    expect(cart.checkout_modal).to_contain_text("Register / Login account to proceed on checkout.")
    cart.click_and_wait(cart.register_login_link)
    expect(page).to_have_url("https://automationexercise.com/login")
