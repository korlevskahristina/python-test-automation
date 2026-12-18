import pytest

from src.api.petstore_client import PetstoreClient
from src.api.shop_client import ShopApiClient
from src.data.factories import build_pet, build_user


def pytest_collection_modifyitems(items):
    # Everything in tests/api is an API test.
    for item in items:
        if "tests/api" in str(item.path):
            item.add_marker(pytest.mark.api)


@pytest.fixture(scope="session")
def petstore() -> PetstoreClient:
    return PetstoreClient()


@pytest.fixture(scope="session")
def shop_api() -> ShopApiClient:
    return ShopApiClient()


@pytest.fixture
def pet(petstore):
    """A pet created before the test and deleted afterwards (even if the test fails)."""
    data = build_pet()
    response = petstore.add_pet(data)
    assert response.status_code == 200, response.text
    yield data
    petstore.delete_pet(data["id"])


@pytest.fixture
def user(petstore):
    data = build_user()
    assert petstore.create_user(data).status_code == 200
    yield data
    petstore.delete_user(data["username"])
