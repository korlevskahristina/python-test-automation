import re
import time

import allure
import pytest
from playwright.sync_api import Page, expect

from src.api.shop_client import ShopApiClient
from src.config import SHOP_URL
from src.data.factories import shop_account
from src.pages.base_page import BLOCKED_PREFIX, check_site_reachable
from src.pages.auth_pages import LoginPage, SignupPage
from src.pages.cart_page import CartPage, CheckoutPage
from src.pages.contact_page import ContactPage
from src.pages.products_page import ProductDetailsPage, ProductsPage

# The site shows Google ads that cover buttons at random. Blocking them makes the tests
# stable without changing what we test.
# The public demo site can be slow: give assertions 10 s instead of the default 5 s.
expect.set_options(timeout=10_000)

ADS = re.compile(r"googlesyndication|doubleclick|googleads|adservice|fundingchoices|google-analytics|googletagmanager|pagead")


def pytest_collection_modifyitems(items):
    for item in items:
        if "tests/ui" in str(item.path):
            item.add_marker(pytest.mark.ui)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Attach a screenshot and the page address to the Allure report when a UI test fails."""
    outcome = yield
    report = outcome.get_result()
    page = item.funcargs.get("page")
    if report.when == "call" and report.failed and page and not page.is_closed():
        try:
            allure.attach(page.screenshot(full_page=True), "screenshot on failure", allure.attachment_type.PNG)
            allure.attach(page.url, "page url", allure.attachment_type.URI_LIST)
        except Exception:  # the browser may already be gone; the report still has the error
            pass


@pytest.fixture(scope="session")
def base_url():
    return SHOP_URL


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {**browser_context_args, "viewport": {"width": 1366, "height": 900}}


@pytest.fixture(autouse=True)
def block_ads(context):
    context.route(ADS, lambda route: route.abort())


_site_check: dict = {}


@pytest.fixture(autouse=True)
def skip_if_site_blocks_us(page, block_ads):
    """Checked once per run (per worker), with the first test's own page: is the shop refusing this machine?

    A blocked machine can't test the website, so the tests are skipped with the reason,
    instead of failing for something that has nothing to do with the shop's behaviour.
    """
    if "reason" not in _site_check:
        _site_check["reason"] = check_site_reachable(page, SHOP_URL)
    if _site_check["reason"]:
        pytest.skip(BLOCKED_PREFIX + _site_check["reason"])


@pytest.fixture
def account():
    """A shop account created through the API before the test and deleted after it."""
    api = ShopApiClient()
    data = shop_account()
    # Test setup, not the thing under test: retry if the busy public server answers with an error page.
    for attempt in range(3):
        response = api.create_account(data)
        try:
            body = response.json()
        except ValueError:
            body = {"responseCode": response.status_code, "message": response.text[:200]}
        if body.get("responseCode") == 201:
            break
        time.sleep(2)
    assert body.get("responseCode") == 201, f"could not create test account: {body}"
    yield data
    api.delete_account(data["email"], data["password"])


@pytest.fixture
def logged_in(page: Page, account) -> dict:
    LoginPage(page).open().login(account["email"], account["password"])
    return account


# Page objects as fixtures, so tests just ask for what they need.
@pytest.fixture
def products(page): return ProductsPage(page)
@pytest.fixture
def details(page): return ProductDetailsPage(page)
@pytest.fixture
def cart(page): return CartPage(page)
@pytest.fixture
def checkout(page): return CheckoutPage(page)
@pytest.fixture
def login_page(page): return LoginPage(page)
@pytest.fixture
def signup(page): return SignupPage(page)
@pytest.fixture
def contact(page): return ContactPage(page)
