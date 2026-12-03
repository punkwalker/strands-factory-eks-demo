"""Orders service for the Strands Factory on Amazon EKS demo."""

from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="orders", version="0.1.0")

# Shipping price in cents, by the weight in grams of the heaviest item.
SHIPPING_TIERS = [
    (500, 499),
    (2000, 899),
    (10000, 1499),
]
SHIPPING_OVERSIZE = 2999


class Item(BaseModel):
    sku: str = Field(min_length=1)
    quantity: int = Field(gt=0)
    unit_price: int = Field(ge=0, description="Price in cents")
    weight: int = Field(ge=0, description="Weight in grams")


class Cart(BaseModel):
    items: list[Item] = Field(min_length=1)


class Order(BaseModel):
    item_count: int
    subtotal: int
    shipping: int
    total: int


def shipping_for(items: list[Item]) -> int:
    heaviest = max(item.weight for item in items)
    for limit, price in SHIPPING_TIERS:
        if heaviest <= limit:
            return price
    return SHIPPING_OVERSIZE


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/orders", response_model=Order)
def create_order(cart: Cart) -> Order:
    subtotal = sum(item.unit_price * item.quantity for item in cart.items)
    shipping = shipping_for(cart.items)
    return Order(
        item_count=sum(item.quantity for item in cart.items),
        subtotal=subtotal,
        shipping=shipping,
        total=subtotal + shipping,
    )
