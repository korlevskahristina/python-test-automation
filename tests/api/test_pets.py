"""Pet endpoints: full CRUD plus search."""
import pytest

from src.api.models import ApiMessage, Pet
from src.data.factories import build_pet


@pytest.mark.smoke
def test_create_pet(petstore):
    data = build_pet()

    response = petstore.add_pet(data)

    assert response.status_code == 200
    assert response.headers["Content-Type"].startswith("application/json")
    pet = Pet.model_validate(response.json())  # contract check
    assert pet.model_dump(exclude_none=True) == data
    petstore.delete_pet(data["id"])


def test_get_pet_by_id(petstore, pet):
    response = petstore.get_pet(pet["id"])

    assert response.status_code == 200
    assert Pet.model_validate(response.json()).name == pet["name"]


def test_update_pet_with_put(petstore, pet):
    changed = {**pet, "name": "Renamed", "status": "sold"}

    response = petstore.update_pet(changed)

    assert response.status_code == 200
    assert petstore.get_pet(pet["id"]).json()["status"] == "sold"  # really saved


def test_update_pet_with_form_data(petstore, pet):
    response = petstore.update_pet_form(pet["id"], name="Form name", status="pending")

    assert response.status_code == 200
    saved = petstore.get_pet(pet["id"]).json()
    assert (saved["name"], saved["status"]) == ("Form name", "pending")


def test_delete_pet(petstore):
    data = build_pet()
    petstore.add_pet(data)

    response = petstore.delete_pet(data["id"])

    assert response.status_code == 200
    assert ApiMessage.model_validate(response.json()).message == str(data["id"])
    assert petstore.get_pet(data["id"]).status_code == 404


def test_deleted_pet_cannot_be_deleted_again(petstore):
    data = build_pet()
    petstore.add_pet(data)
    petstore.delete_pet(data["id"])

    assert petstore.delete_pet(data["id"]).status_code == 404


def test_pet_that_does_not_exist_returns_404(petstore):
    response = petstore.get_pet(0)

    assert response.status_code == 404
    assert ApiMessage.model_validate(response.json()).message == "Pet not found"


# The public Petstore is shared by many users and its search sometimes answers 500
# for a moment. Retry those two tests (up to 2 times) instead of failing the build.
public_search_retry = pytest.mark.flaky(reruns=2, reruns_delay=2, only_rerun=["AssertionError", "TypeError"])


@public_search_retry
@pytest.mark.parametrize("status", ["available", "pending", "sold"])
def test_find_by_status_returns_only_that_status(petstore, status):
    response = petstore.find_by_status(status)

    assert response.status_code == 200
    statuses = {pet.get("status") for pet in response.json()}
    assert statuses <= {status}


@public_search_retry
def test_find_by_status_includes_a_new_pet(petstore, pet):
    ids = [p["id"] for p in petstore.find_by_status("available").json()]
    assert pet["id"] in ids


@pytest.mark.parametrize(
    "name",
    ["A", "Ünïcödé Ğřęťäł 🐶", "x" * 255, "<script>alert(1)</script>", "Robert'); DROP TABLE pets;--"],
    ids=["one-char", "unicode-emoji", "255-chars", "html", "sql-like"],
)
def test_unusual_names_are_stored_unchanged(petstore, name):
    data = build_pet(name=name)
    try:
        petstore.add_pet(data)
        assert petstore.get_pet(data["id"]).json()["name"] == name
    finally:
        petstore.delete_pet(data["id"])
