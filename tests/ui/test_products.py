import re

import pytest
from playwright.sync_api import expect

from src.api.shop_client import ShopApiClient


@pytest.mark.smoke
def test_products_page_lists_all_products(products):
    products.open()
    expected = len(ShopApiClient().products().json()["products"])  # API as the source of truth
    expect(products.cards).to_have_count(expected)


@pytest.mark.parametrize("term", ["Top", "Jeans", "Dress"])
def test_search_shows_only_matching_products(products, term):
    products.open()
    products.search(term)

    expect(products.results_title).to_have_text("Searched Products")
    names = products.names.all_inner_texts()
    assert names, f"no results for {term!r}"
    api_names = {p["name"] for p in ShopApiClient().search(term).json()["products"]}
    assert set(names) == api_names  # UI shows the same products as the API


def test_search_with_no_match_shows_no_products(products):
    products.open()
    products.search("zzzz-no-such-product")
    expect(products.cards).to_have_count(0)


def test_product_details(products, details, page):
    products.open()
    products.open_details("Blue Top")

    expect(page).to_have_url(re.compile(r"/product_details/\d+"))
    expect(details.name).to_have_text("Blue Top")
    expect(details.category).to_have_text("Category: Women > Tops")
    expect(details.price).to_have_text("Rs. 500")
    expect(details.availability).to_contain_text("In Stock")
    expect(details.brand).to_contain_text("Polo")


def test_filter_by_category(products, page):
    products.open()
    products.filter_category("Women", "Dress")

    expect(page.locator(".features_items h2.title")).to_have_text("Women - Dress Products")
    expect(products.cards.first).to_be_visible()


def test_filter_by_brand(products, page):
    products.open()
    products.filter_brand("Polo")

    expect(page.locator(".features_items h2.title")).to_have_text("Brand - Polo Products")
    api_polo = [p for p in ShopApiClient().products().json()["products"] if p["brand"] == "Polo"]
    expect(products.cards).to_have_count(len(api_polo))
