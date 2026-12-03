from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_healthz() -> None:
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_order_totals() -> None:
    cart = {
        "items": [
            {"sku": "mug", "quantity": 2, "unit_price": 1200, "weight": 400},
            {"sku": "tea", "quantity": 1, "unit_price": 800, "weight": 250},
        ]
    }
    response = client.post("/orders", json=cart)
    assert response.status_code == 200
    assert response.json() == {
        "item_count": 3,
        "subtotal": 3200,
        "shipping": 499,
        "total": 3699,
    }


def test_shipping_uses_heaviest_item() -> None:
    cart = {
        "items": [
            {"sku": "kettle", "quantity": 1, "unit_price": 4500, "weight": 1800},
            {"sku": "tea", "quantity": 3, "unit_price": 800, "weight": 250},
        ]
    }
    response = client.post("/orders", json=cart)
    assert response.status_code == 200
    assert response.json()["shipping"] == 899


def test_oversize_shipping() -> None:
    cart = {"items": [{"sku": "desk", "quantity": 1, "unit_price": 25000, "weight": 30000}]}
    response = client.post("/orders", json=cart)
    assert response.status_code == 200
    assert response.json()["shipping"] == 2999


def test_rejects_zero_quantity() -> None:
    cart = {"items": [{"sku": "mug", "quantity": 0, "unit_price": 1200, "weight": 400}]}
    response = client.post("/orders", json=cart)
    assert response.status_code == 422


def test_rejects_empty_cart() -> None:
    response = client.post("/orders", json={"items": []})
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "items"]
