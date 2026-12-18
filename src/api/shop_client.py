from src.api.base_client import BaseClient
from src.config import SHOP_URL


class ShopApiClient(BaseClient):
    """Client for the Automation Exercise shop API (https://automationexercise.com/api_list).

    Note: this API always answers with HTTP 200 and puts the real status in the body
    ("responseCode"). See BUGS.md, BUG-007.
    """

    def __init__(self, base_url: str = SHOP_URL):
        super().__init__(f"{base_url}/api")

    def products(self):
        return self.get("/productsList")

    def brands(self):
        return self.get("/brandsList")

    def search(self, term: str | None):
        data = {} if term is None else {"search_product": term}
        return self.post("/searchProduct", data=data)

    def verify_login(self, email: str | None, password: str | None):
        data = {k: v for k, v in {"email": email, "password": password}.items() if v is not None}
        return self.post("/verifyLogin", data=data)

    def create_account(self, account: dict):
        """Test-data helper: create a shop account through the API (faster than the sign-up form)."""
        return self.post("/createAccount", data={
            "name": account["name"], "email": account["email"], "password": account["password"],
            "title": "Mrs", "birth_date": "1", "birth_month": "1", "birth_year": "1995",
            "firstname": account["first_name"], "lastname": account["last_name"], "company": "",
            "address1": account["address"], "address2": "", "country": account["country"],
            "zipcode": account["zipcode"], "state": account["state"], "city": account["city"],
            "mobile_number": account["mobile"],
        })

    def delete_account(self, email: str, password: str):
        return self.delete("/deleteAccount", data={"email": email, "password": password})
