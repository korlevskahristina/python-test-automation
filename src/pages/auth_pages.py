import allure
from playwright.sync_api import Page

from src.pages.base_page import BasePage


class LoginPage(BasePage):
    """The /login page holds both forms: log in (left) and new user sign-up (right)."""

    path = "/login"

    def __init__(self, page: Page):
        super().__init__(page)
        self.login_email = page.locator("[data-qa=login-email]")
        self.login_password = page.locator("[data-qa=login-password]")
        self.login_button = page.locator("[data-qa=login-button]")
        self.login_error = page.locator(".login-form p")
        self.signup_name = page.locator("[data-qa=signup-name]")
        self.signup_email = page.locator("[data-qa=signup-email]")
        self.signup_button = page.locator("[data-qa=signup-button]")
        self.signup_error = page.locator(".signup-form p")

    def login(self, email: str, password: str):
        # A "with" step (not a decorator) so the password is not shown in the report.
        with allure.step(f"Log in as {email}"):
            self.login_email.fill(email)
            self.login_password.fill(password)
            self.click_and_wait(self.login_button)

    @allure.step("Start sign-up for {email}")
    def start_signup(self, name: str, email: str):
        self.signup_name.fill(name)
        self.signup_email.fill(email)
        self.click_and_wait(self.signup_button)


class SignupPage(BasePage):
    """Second step of sign-up: 'Enter Account Information'."""

    def __init__(self, page: Page):
        super().__init__(page)
        self.heading = page.get_by_role("heading", name="Enter Account Information")
        self.create_button = page.locator("[data-qa=create-account]")
        self.account_created = page.locator("[data-qa=account-created]")
        self.continue_button = page.locator("[data-qa=continue-button]")
        self.account_deleted = page.locator("[data-qa=account-deleted]")

    def fill_account(self, account: dict):
        q = lambda name: self.page.locator(f"[data-qa={name}]")
        self.page.locator("#id_gender2").check()
        q("password").fill(account["password"])
        q("days").select_option("15")
        q("months").select_option("6")
        q("years").select_option("1995")
        q("first_name").fill(account["first_name"])
        q("last_name").fill(account["last_name"])
        q("address").fill(account["address"])
        q("country").select_option(account["country"])
        q("state").fill(account["state"])
        q("city").fill(account["city"])
        q("zipcode").fill(account["zipcode"])
        q("mobile_number").fill(account["mobile"])

    def create(self, account: dict):
        with allure.step(f"Fill in account details and create the account for {account['email']}"):
            self.fill_account(account)
            self.click_and_wait(self.create_button)
