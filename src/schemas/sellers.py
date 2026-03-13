from pydantic import BaseModel, ConfigDict
from .books import ReturnedBook

__all__ = [
    "IncomingSeller",
    "PatchSeller",
    "ReturnedSeller",
    "ReturnedSellerWithBooks",
    "ReturnedAllSellers",
]


class BaseSeller(BaseModel):
    first_name: str
    last_name: str
    email: str


class PatchSeller(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    email: str | None = None


class IncomingSeller(BaseSeller):
    password: str


class ReturnedSeller(BaseSeller):
    model_config = ConfigDict(from_attributes=True)

    id: int


class ReturnedSellerWithBooks(ReturnedSeller):
    books: list[ReturnedBook] = []


class ReturnedAllSellers(BaseModel):
    sellers: list[ReturnedSeller]