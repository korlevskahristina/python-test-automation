"""Test data builders: every test gets fresh, unique data and only sets what matters to it."""
import random
import time
import uuid


def unique_id() -> int:
    # Large random ids, so parallel runs and other Petstore users don't collide.
    return random.randint(10**9, 9 * 10**9)


def build_pet(**overrides) -> dict:
    pet = {
        "id": unique_id(),
        "name": f"QA-dog-{uuid.uuid4().hex[:6]}",
        "photoUrls": ["https://example.com/dog.jpg"],
        "category": {"id": 1, "name": "Dogs"},
        "tags": [{"id": 1, "name": "qa"}],
        "status": "available",
    }
    pet.update(overrides)
    return pet


def build_order(pet_id: int, **overrides) -> dict:
    order = {"id": unique_id(), "petId": pet_id, "quantity": 1, "status": "placed", "complete": False}
    order.update(overrides)
    return order


def build_user(**overrides) -> dict:
    name = f"qa_{uuid.uuid4().hex[:10]}"
    user = {
        "id": unique_id(),
        "username": name,
        "firstName": "Ana",
        "lastName": "Tester",
        "email": f"{name}@example.com",
        "password": "S3cure-pass!",
        "phone": "+491234567",
        "userStatus": 1,
    }
    user.update(overrides)
    return user


def shop_account() -> dict:
    """A throwaway account for the Automation Exercise shop (deleted after each test)."""
    stamp = f"{int(time.time())}{uuid.uuid4().hex[:4]}"
    return {
        "name": "Ana Tester",
        "email": f"qa.tester.{stamp}@example.com",
        "password": "Pw-123456",
        "first_name": "Ana",
        "last_name": "Tester",
        "address": "Teststrasse 1",
        "country": "Canada",
        "state": "Ontario",
        "city": "Toronto",
        "zipcode": "M5H 2N2",
        "mobile": "+14165550100",
    }
