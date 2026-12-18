"""Pydantic models = the API contract. Parsing a response with them fails if a field is missing or has the wrong type."""
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict


class Category(BaseModel):
    id: int
    name: str


class Tag(BaseModel):
    id: int
    name: str


class Pet(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: int
    name: str
    photoUrls: list[str]
    category: Optional[Category] = None
    tags: list[Tag] = []
    status: Optional[Literal["available", "pending", "sold"]] = None


class Order(BaseModel):
    id: int
    petId: int
    quantity: int
    status: Literal["placed", "approved", "delivered"]
    complete: bool
    shipDate: Optional[str] = None


class User(BaseModel):
    id: int
    username: str
    firstName: str
    lastName: str
    email: str
    password: str
    phone: str
    userStatus: int


class ApiMessage(BaseModel):
    code: int
    type: str
    message: str


class ShopProduct(BaseModel):
    id: int
    name: str
    price: str
    brand: str
    category: dict
