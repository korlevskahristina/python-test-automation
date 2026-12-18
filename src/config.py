"""Settings from environment variables, with defaults for the public practice systems."""
import os

PETSTORE_URL = os.getenv("PETSTORE_URL", "https://petstore.swagger.io/v2")
SHOP_URL = os.getenv("SHOP_URL", "https://automationexercise.com")
TIMEOUT = float(os.getenv("HTTP_TIMEOUT", "20"))
