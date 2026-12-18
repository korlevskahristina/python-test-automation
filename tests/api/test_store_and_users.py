"""Store (orders, inventory) and user endpoints."""
import pytest

from src.api.models import Order, User
from src.data.factories import build_order, build_user


@pytest.mark.smoke
def test_place_and_get_order(petstore, pet):
    data = build_order(pet["id"], quantity=2)

    response = petstore.place_order(data)

    assert response.status_code == 200
    order = Order.model_validate(response.json())
    assert (order.petId, order.quantity, order.status) == (pet["id"], 2, "placed")
    petstore.delete_order(data["id"])


def test_delete_order(petstore, pet):
    data = build_order(pet["id"])
    petstore.place_order(data)

    assert petstore.delete_order(data["id"]).status_code == 200
    assert petstore.get_order(data["id"]).status_code == 404


def test_inventory_counts_are_non_negative_numbers(petstore):
    inventory = petstore.inventory().json()
    assert inventory, "inventory should not be empty"
    assert all(isinstance(count, int) and count >= 0 for count in inventory.values())


def test_create_and_get_user(petstore, user):
    response = petstore.get_user(user["username"])

    assert response.status_code == 200
    assert User.model_validate(response.json()).email == user["email"]


def test_update_user(petstore, user):
    petstore.update_user(user["username"], {**user, "lastName": "Updated"})
    assert petstore.get_user(user["username"]).json()["lastName"] == "Updated"


def test_delete_user(petstore):
    data = build_user()
    petstore.create_user(data)

    assert petstore.delete_user(data["username"]).status_code == 200
    assert petstore.get_user(data["username"]).status_code == 404


def test_login_with_valid_credentials(petstore, user):
    response = petstore.login(user["username"], user["password"])

    assert response.status_code == 200
    assert "logged in user session" in response.json()["message"]
    assert response.headers.get("X-Expires-After")
