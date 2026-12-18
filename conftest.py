"""Root conftest: report details for the HTML report and the Allure report."""
import platform

import pytest

from src.config import PETSTORE_URL, SHOP_URL


def pytest_html_report_title(report):
    report.title = "Python test automation: Petstore API + Automation Exercise shop"


def pytest_metadata(metadata):
    metadata["Python"] = platform.python_version()
    metadata["Petstore URL"] = PETSTORE_URL
    metadata["Shop URL"] = SHOP_URL


# Allure groups tests as "API tests / Pets", "Website tests / Cart", ... instead of by file name.
FEATURES = {
    "test_pets": "Pets",
    "test_store_and_users": "Store and users",
    "test_known_bugs": "Known bugs",
    "test_shop_api": "Shop API",
    "test_products": "Products and search",
    "test_cart": "Cart",
    "test_account": "Account",
    "test_checkout": "Checkout",
    "test_contact": "Contact form",
}


def pytest_collection_modifyitems(items):
    """Allure details for every test, added when tests are collected (Allure reads them as a test starts)."""
    for item in items:
        epic = "Website tests" if "tests/ui" in str(item.path) else "API tests"
        item.add_marker(pytest.mark.allure_label(epic, label_type="epic"))
        item.add_marker(pytest.mark.allure_label(FEATURES.get(item.path.stem, item.path.stem), label_type="feature"))
        xfail = item.get_closest_marker("xfail")
        if xfail:
            item.add_marker(pytest.mark.allure_label("known bug", label_type="tag"))
            reason = xfail.kwargs.get("reason", "")
            item.add_marker(pytest.mark.allure_description(f"Known bug, expected to fail until it is fixed: {reason}"))
        # Readable names: test_add_two_products_to_cart -> "Add two products to cart".
        func = getattr(item, "function", None)
        if func and not hasattr(func, "__allure_display_name__"):
            func.__allure_display_name__ = item.originalname.removeprefix("test_").replace("_", " ").capitalize()
