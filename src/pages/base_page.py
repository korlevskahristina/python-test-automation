import allure
from playwright.sync_api import Locator, Page


class SiteOverloaded(Exception):
    """The public demo site answered with its "under heavy load (queue full)" page.

    This is an outage of the shared site, not a test failure, so pytest reruns
    tests that fail with this error (see --only-rerun in pytest.ini).
    """


BLOCKED_PREFIX = "Website not reachable from here: "


def blocked_by_cloudflare(status: int, headers: dict) -> bool:
    """The shop's Cloudflare protection sometimes refuses cloud servers (like GitHub Actions
    runners) with "403 Forbidden" and a blank page. It never happens from a normal computer."""
    return status == 403 and "cloudflare" in headers.get("server", "").lower()


def check_site_reachable(page, url: str) -> str | None:
    """Open the site once. Returns a reason if Cloudflare blocks this machine, else None."""
    response = page.goto(url, wait_until="commit")
    if response and blocked_by_cloudflare(response.status, response.headers):
        return f"{url} blocked this machine (Cloudflare 403, cf-ray {response.headers.get('cf-ray', '?')})"
    return None


class BasePage:
    """Header navigation, shared by every page."""

    path = "/"

    def __init__(self, page: Page):
        self.page = page
        self.nav = page.locator(".shop-menu")
        self.logged_in_as: Locator = self.nav.locator("li", has_text="Logged in as")
        self.logout_link = self.nav.get_by_role("link", name="Logout")
        self.delete_account_link = self.nav.get_by_role("link", name="Delete Account")
        self.cart_link = self.nav.get_by_role("link", name="Cart")

    def click_and_wait(self, locator: Locator):
        """Click something that opens a new page and wait until that page has fully loaded.

        The site attaches its button handlers only when a page is fully loaded; clicking
        earlier does nothing (seen in a trace: no add-to-cart request was sent).
        """
        with self.page.expect_navigation(wait_until="load"):
            locator.click()
        self.check_not_overloaded()

    def click_and_check_request(self, locator: Locator, url_part: str):
        """Click something that sends a background request (like "Add to cart") and make sure
        the site was not too busy to handle it: it answers 503 then (seen in a CI trace)."""
        with self.page.expect_response(lambda r: url_part in r.url) as info:
            locator.click()
        if info.value.status == 503:
            raise SiteOverloaded(f"{info.value.url} answered 503 (site too busy)")

    def check_not_overloaded(self):
        # The overload page is tiny, so checking its first heading is enough and fast.
        heading = self.page.locator("h1, h2").first
        if heading.count() and "under heavy load" in heading.inner_text():
            raise SiteOverloaded(f"{self.page.url} is under heavy load (queue full)")

    def open(self):
        with allure.step(f"Open {self.path}"):
            self.page.goto(self.path)
            self.check_not_overloaded()
        return self
