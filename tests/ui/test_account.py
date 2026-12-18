import pytest
from playwright.sync_api import expect

from src.data.factories import shop_account


@pytest.mark.smoke
def test_sign_up_new_user_and_delete_account(login_page, signup, page):
    account = shop_account()
    login_page.open()

    login_page.start_signup(account["name"], account["email"])
    expect(signup.heading).to_be_visible()
    signup.create(account)

    expect(signup.account_created).to_have_text("Account Created!")
    signup.click_and_wait(signup.continue_button)
    expect(signup.logged_in_as).to_have_text(f"Logged in as {account['name']}")

    # Clean up through the UI as well: this is part of the journey.
    signup.click_and_wait(signup.delete_account_link)
    expect(signup.account_deleted).to_have_text("Account Deleted!")


def test_sign_up_with_an_existing_email_is_refused(login_page, account):
    login_page.open()
    login_page.start_signup("Someone Else", account["email"])
    expect(login_page.signup_error).to_have_text("Email Address already exist!")


def test_login_with_valid_credentials(login_page, account):
    login_page.open()
    login_page.login(account["email"], account["password"])
    expect(login_page.logged_in_as).to_have_text(f"Logged in as {account['name']}")


@pytest.mark.parametrize(
    "email, password",
    [("nobody.here@example.com", "whatever"), (None, "wrong-password")],
    ids=["unknown-user", "wrong-password"],
)
def test_login_with_invalid_credentials(login_page, account, email, password):
    login_page.open()
    login_page.login(email or account["email"], password)
    expect(login_page.login_error).to_have_text("Your email or password is incorrect!")
    expect(login_page.logged_in_as).to_have_count(0)


def test_empty_login_form_is_blocked_by_the_browser(login_page, page):
    login_page.open()
    login_page.login_button.click()
    # HTML5 'required' validation keeps the user on the page.
    assert login_page.login_email.evaluate("e => e.validity.valueMissing")
    expect(page).to_have_url("https://automationexercise.com/login")


def test_logout(login_page, logged_in, page):
    login_page.click_and_wait(login_page.logout_link)
    expect(page).to_have_url("https://automationexercise.com/login")
    expect(login_page.logged_in_as).to_have_count(0)
