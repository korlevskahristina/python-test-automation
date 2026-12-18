from pathlib import Path

import pytest
from playwright.sync_api import expect


@pytest.fixture
def attachment(tmp_path) -> Path:
    file = tmp_path / "bug-report.txt"
    file.write_text("Steps to reproduce: ...\nExpected: ...\nActual: ...\n")
    return file


@pytest.mark.smoke
def test_contact_form_with_file_upload(contact, attachment):
    contact.open()
    contact.send("Ana Tester", "ana.tester@example.com", "Question about my order", "Hello, this is a test message.", attachment)
    expect(contact.success).to_have_text("Success! Your details have been submitted successfully.")


def test_email_is_required(contact):
    contact.open()
    assert contact.email.evaluate("e => e.required")


@pytest.mark.xfail(reason="BUG-009: a message with only an email address is accepted", strict=True)
def test_message_without_name_subject_and_text_is_refused(contact):
    contact.open()
    contact.send(name="", email="ana.tester@example.com", subject="", message="")
    expect(contact.success).to_be_hidden(timeout=5_000)


def test_invalid_email_is_blocked_by_the_browser(contact):
    contact.open()
    contact.email.fill("not-an-email")
    assert contact.email.evaluate("e => e.validity.typeMismatch")
