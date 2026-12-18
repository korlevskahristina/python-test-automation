from pathlib import Path

import allure
from playwright.sync_api import Page

from src.pages.base_page import BasePage


class ContactPage(BasePage):
    path = "/contact_us"

    def __init__(self, page: Page):
        super().__init__(page)
        q = lambda name: page.locator(f"form [data-qa={name}]")
        self.name = q("name")
        self.email = q("email")
        self.subject = q("subject")
        self.message = q("message")
        self.file = page.locator("input[name=upload_file]")
        self.submit = q("submit-button")
        self.success = page.locator(".contact-form .status.alert-success")

    @allure.step("Send a contact message as {email}")
    def send(self, name: str, email: str, subject: str, message: str, attachment: Path | None = None):
        self.name.fill(name)
        self.email.fill(email)
        self.subject.fill(subject)
        self.message.fill(message)
        if attachment:
            self.file.set_input_files(attachment)
        self.page.once("dialog", lambda dialog: dialog.accept())  # "Press OK to proceed!"
        self.submit.click()
