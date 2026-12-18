"""Negative tests that fail because of bugs in the Petstore API.

Each is marked xfail(strict=True): the suite stays green while the bug exists,
and turns red the day it is fixed, as a reminder to update the test.
Details and steps to reproduce: BUGS.md.
"""
import pytest

from src.data.factories import build_order, build_pet


def known_bug(bug_id: str, title: str):
    return pytest.mark.xfail(reason=f"{bug_id}: {title}", strict=True)


@known_bug("BUG-001", "a pet without name and photoUrls is accepted")
def test_pet_without_required_fields_is_rejected(petstore):
    response = petstore.add_pet({})
    if response.ok:
        petstore.delete_pet(response.json()["id"])
    assert response.status_code in (400, 405)


@known_bug("BUG-002", "text id gives 404 with a Java exception instead of 400")
def test_text_pet_id_returns_400_without_internal_details(petstore):
    response = petstore.get_pet("abc")
    assert response.status_code == 400
    assert "Exception" not in response.text


def test_text_pet_id_is_not_found(petstore):
    """The part that works today: a text id doesn't return a pet."""
    assert petstore.get_pet("abc").status_code == 404


def test_broken_json_returns_400(petstore):
    response = petstore.post("/pet", data='{"id": 1,', headers={"Content-Type": "application/json"})
    assert response.status_code == 400


@known_bug("BUG-003", "wrong data types cause 500 instead of 400")
@pytest.mark.parametrize(
    "body",
    [{"id": "x", "name": "a", "photoUrls": []}, {"id": 1, "name": "a", "photoUrls": "not-a-list"}],
    ids=["id-as-text", "photoUrls-as-text"],
)
def test_wrong_data_types_return_400(petstore, body):
    assert petstore.add_pet(body).status_code == 400


@known_bug("BUG-004", "an order with negative quantity is accepted")
def test_order_with_negative_quantity_is_rejected(petstore, pet):
    order = build_order(pet["id"], quantity=-5)
    response = petstore.place_order(order)
    if response.ok:
        petstore.delete_order(order["id"])
    assert response.status_code == 400


@known_bug("BUG-005", "login succeeds with any username and password")
def test_login_with_unknown_user_is_rejected(petstore):
    response = petstore.login("no_such_user_xyz", "wrong-password")
    assert response.status_code in (400, 401)


@known_bug("BUG-006", "invalid status value gives 200 and an empty list instead of 400")
def test_find_by_invalid_status_returns_400(petstore):
    assert petstore.find_by_status("nonsense").status_code == 400


@known_bug("BUG-008", "a status outside available/pending/sold is accepted")
def test_pet_with_invalid_status_is_rejected(petstore):
    pet = build_pet(status="flying")
    response = petstore.add_pet(pet)
    if response.ok:
        petstore.delete_pet(pet["id"])
    assert response.status_code in (400, 405)
