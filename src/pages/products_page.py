import re

import allure
from playwright.sync_api import Locator, Page, expect

from src.pages.base_page import BasePage


class ProductsPage(BasePage):
    path = "/products"

    def __init__(self, page: Page):
        super().__init__(page)
        self.search_input = page.locator("#search_product")
        self.search_button = page.locator("#submit_search")
        self.results_title = page.locator(".features_items h2.title")
        self.cards = page.locator(".features_items .product-image-wrapper")
        self.names = page.locator(".features_items .productinfo p")
        self.added_modal = page.locator("#cartModal")
        self.view_cart_link = self.added_modal.get_by_role("link", name="View Cart")
        self.continue_button = self.added_modal.get_by_role("button", name="Continue Shopping")

    @allure.step("Search for {term}")
    def search(self, term: str):
        self.search_input.fill(term)
        self.click_and_wait(self.search_button)

    def card(self, name: str) -> Locator:
        return self.cards.filter(has=self.page.locator(".productinfo p", has_text=re.compile(f"^{re.escape(name)}$")))

    @allure.step("Add {name} to the cart")
    def add_to_cart(self, name: str):
        # Hovering a product slides an overlay with its own "Add to cart" button over the card;
        # that overlay button is what a real user clicks.
        card = self.card(name)
        card.hover()
        overlay_button = card.locator(".product-overlay a.add-to-cart")
        expect(overlay_button).to_be_visible()
        self.click_and_check_request(overlay_button, "/add_to_cart/")
        expect(self.added_modal).to_be_visible()

    @allure.step("Continue shopping")
    def continue_shopping(self):
        self.continue_button.click()
        expect(self.added_modal).to_be_hidden()

    @allure.step("Open details of {name}")
    def open_details(self, name: str):
        self.click_and_wait(self.card(name).get_by_role("link", name="View Product"))

    @allure.step("Filter by category {group} > {sub}")
    def filter_category(self, group: str, sub: str):
        self.page.locator(".left-sidebar .panel-title a", has_text=group).click()
        self.click_and_wait(self.page.locator(f"#{group} a", has_text=sub))

    @allure.step("Filter by brand {brand}")
    def filter_brand(self, brand: str):
        self.click_and_wait(self.page.locator(".brands-name a", has_text=brand))


class ProductDetailsPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        info = page.locator(".product-information")
        self.name = info.locator("h2")
        self.category = info.locator("p", has_text="Category:")
        self.price = info.locator("span > span")
        self.availability = info.locator("p", has_text="Availability:")
        self.brand = info.locator("p", has_text="Brand:")
        self.quantity = page.locator("#quantity")
        self.add_button = info.get_by_role("button", name="Add to cart")
        self.view_cart_link = page.locator("#cartModal").get_by_role("link", name="View Cart")

    @allure.step("Add {quantity} to the cart")
    def add_quantity(self, quantity: int):
        self.quantity.fill(str(quantity))
        self.click_and_check_request(self.add_button, "/add_to_cart/")
        expect(self.page.locator("#cartModal")).to_be_visible()
