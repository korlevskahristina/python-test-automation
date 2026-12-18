from src.api.base_client import BaseClient
from src.config import PETSTORE_URL


class PetstoreClient(BaseClient):
    """Client for the Swagger Petstore API (https://petstore.swagger.io)."""

    def __init__(self, base_url: str = PETSTORE_URL):
        super().__init__(base_url)

    # pets
    def add_pet(self, pet: dict):
        return self.post("/pet", json=pet)

    def update_pet(self, pet: dict):
        return self.put("/pet", json=pet)

    def get_pet(self, pet_id):
        return self.get(f"/pet/{pet_id}")

    def delete_pet(self, pet_id):
        return self.delete(f"/pet/{pet_id}", headers={"api_key": "special-key"})

    def find_by_status(self, *statuses: str):
        return self.get("/pet/findByStatus", params={"status": ",".join(statuses)})

    def update_pet_form(self, pet_id, name: str, status: str):
        return self.post(f"/pet/{pet_id}", data={"name": name, "status": status})

    # store
    def place_order(self, order: dict):
        return self.post("/store/order", json=order)

    def get_order(self, order_id):
        return self.get(f"/store/order/{order_id}")

    def delete_order(self, order_id):
        return self.delete(f"/store/order/{order_id}")

    def inventory(self):
        return self.get("/store/inventory")

    # users
    def create_user(self, user: dict):
        return self.post("/user", json=user)

    def get_user(self, username: str):
        return self.get(f"/user/{username}")

    def update_user(self, username: str, user: dict):
        return self.put(f"/user/{username}", json=user)

    def delete_user(self, username: str):
        return self.delete(f"/user/{username}")

    def login(self, username: str, password: str):
        return self.get("/user/login", params={"username": username, "password": password})
