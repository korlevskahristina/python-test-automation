"""Automation Exercise shop API. It reports errors inside the body ("responseCode"),
so tests check both the HTTP status and the body."""
import pytest

from src.api.models import ShopProduct


@pytest.mark.smoke
def test_product_list(shop_api):
    response = shop_api.products()

    assert response.status_code == 200
    body = response.json()
    assert body["responseCode"] == 200
    products = [ShopProduct.model_validate(p) for p in body["products"]]
    assert len(products) > 0
    assert all(p.price.startswith("Rs. ") for p in products)
    assert len({p.id for p in products}) == len(products), "product ids must be unique"


def test_brand_list(shop_api):
    body = shop_api.brands().json()
    assert body["responseCode"] == 200
    assert {"Polo", "H&M"} <= {b["brand"] for b in body["brands"]}


@pytest.mark.parametrize("term", ["top", "jean", "dress"])
def test_search_returns_matching_products(shop_api, term):
    body = shop_api.search(term).json()

    assert body["responseCode"] == 200
    assert body["products"], f"no products found for {term!r}"
    for product in body["products"]:
        text = f"{product['name']} {product['category']['category']}".lower()
        assert term in text


def test_search_without_parameter_reports_bad_request(shop_api):
    body = shop_api.search(None).json()
    assert body["responseCode"] == 400
    assert "search_product parameter is missing" in body["message"]


def test_wrong_method_reports_405(shop_api):
    body = shop_api.post("/productsList").json()
    assert body["responseCode"] == 405


def test_login_with_unknown_user_reports_404(shop_api):
    body = shop_api.verify_login("nobody.here@example.com", "x").json()
    assert body == {"responseCode": 404, "message": "User not found!"}


def test_login_without_email_reports_400(shop_api):
    body = shop_api.verify_login(None, "x").json()
    assert body["responseCode"] == 400


@pytest.mark.xfail(reason="BUG-007: errors are returned with HTTP status 200", strict=True)
def test_errors_use_real_http_status_codes(shop_api):
    assert shop_api.search(None).status_code == 400
