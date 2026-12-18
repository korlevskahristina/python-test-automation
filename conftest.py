"""Root conftest: adds environment details to the HTML report."""
import platform

from src.config import PETSTORE_URL, SHOP_URL


def pytest_html_report_title(report):
    report.title = "Python test automation: Petstore API + Automation Exercise shop"


def pytest_metadata(metadata):
    metadata["Python"] = platform.python_version()
    metadata["Petstore URL"] = PETSTORE_URL
    metadata["Shop URL"] = SHOP_URL
