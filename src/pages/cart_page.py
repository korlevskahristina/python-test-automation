from dataclasses import dataclass

import allure
from playwright.sync_api import Page

from src.pages.base_page import BasePage


def rupees(text: str) -> int:
    """'Rs. 1,500' -> 1500"""
    return int(text.replace("Rs.", "").replace(",", "").strip())


@dataclass
class CartLine:
    name: str
    price: int
    quantity: int
    total: int


class CartPage(BasePage):
    path = "/view_cart"

    def __init__(self, page: Page):
        super().__init__(page)
        self.rows = page.locator("#cart_info_table tbody tr[id^=product]")
        self.empty_message = page.locator("#empty_cart")
        self.checkout_button = page.get_by_text("Proceed To Checkout")
        self.checkout_modal = page.locator("#checkoutModal")
        self.register_login_link = self.checkout_modal.get_by_role("link", name="Register / Login")

    @allure.step("Read the cart lines")
    def lines(self) -> list[CartLine]:
        self.rows.first.wait_for()
        return [
            CartLine(
                name=row.locator(".cart_description h4").inner_text(),
                price=rupees(row.locator(".cart_price").inner_text()),
                quantity=int(row.locator(".cart_quantity").inner_text()),
                total=rupees(row.locator(".cart_total_price").inner_text()),
            )
            for row in self.rows.all()
        ]

    @allure.step("Remove {name} from the cart")
    def remove(self, name: str):
        self.rows.filter(has_text=name).locator(".cart_quantity_delete").click()


class CheckoutPage(BasePage):
    path = "/checkout"

    def __init__(self, page: Page):
        super().__init__(page)
        self.delivery_address = page.locator("#address_delivery")
        self.billing_address = page.locator("#address_invoice")
        self.rows = page.locator("#cart_info tbody tr[id^=product]")
        self.grand_total = page.locator("#cart_info tr", has_text="Total Amount").locator(".cart_total_price")
        self.comment = page.locator("textarea[name=message]")
        self.place_order = page.get_by_role("link", name="Place Order")
