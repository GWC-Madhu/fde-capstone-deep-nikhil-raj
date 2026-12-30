"""Automated tests for the Product Management REST API (Phase 9)."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

import main

TEST_API_KEY = "test-secret-key"
AUTH_HEADERS = {"X-API-Key": TEST_API_KEY}

client = TestClient(main.app)


@pytest.fixture(autouse=True)
def reset_state(monkeypatch: pytest.MonkeyPatch) -> None:
    """Reset in-memory storage and set PRODUCT_API_KEY before every test."""
    main.products.clear()
    main.next_id = 1
    monkeypatch.setenv("PRODUCT_API_KEY", TEST_API_KEY)


def _create_sample_product(
    *,
    name: str = "Wireless Mouse",
    description: str | None = "Ergonomic optical mouse",
    price: float = 29.99,
    quantity: int = 10,
    available: bool = True,
) -> dict:
    """Helper to create a product via the API and assert HTTP 201."""
    response = client.post(
        "/products",
        json={
            "name": name,
            "description": description,
            "price": price,
            "quantity": quantity,
            "available": available,
        },
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 201
    return response.json()


def test_health_check() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_product_success() -> None:
    response = client.post(
        "/products",
        json={
            "name": "  Mechanical Keyboard  ",
            "price": 89.50,
            "quantity": 15,
        },
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 201
    data = response.json()
    assert data == {
        "id": 1,
        "name": "Mechanical Keyboard",
        "description": None,
        "price": 89.50,
        "quantity": 15,
        "available": True,
    }


@pytest.mark.parametrize("bad_price", [0, -10.5])
def test_create_product_invalid_price(bad_price: float) -> None:
    response = client.post(
        "/products",
        json={"name": "Item", "price": bad_price, "quantity": 5},
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 422


def test_create_product_invalid_quantity() -> None:
    response = client.post(
        "/products",
        json={"name": "Item", "price": 12.0, "quantity": -1},
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 422


def test_create_product_missing_required_fields() -> None:
    response = client.post(
        "/products",
        json={"description": "Missing name, price, and quantity"},
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 422


def test_create_product_blank_name_rejected() -> None:
    response = client.post(
        "/products",
        json={"name": "   ", "price": 10.0, "quantity": 1},
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 422


def test_get_all_products() -> None:
    first = _create_sample_product(name="Mouse", price=25.0)
    second = _create_sample_product(name="Keyboard", price=75.0)

    response = client.get("/products")
    assert response.status_code == 200
    assert response.json() == [first, second]


def test_get_existing_product() -> None:
    created = _create_sample_product(name="USB-C Hub", price=45.0)

    response = client.get(f"/products/{created['id']}")
    assert response.status_code == 200
    assert response.json() == created


def test_get_nonexistent_product() -> None:
    response = client.get("/products/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Product with id 999 not found."}


def test_update_product() -> None:
    created = _create_sample_product(name="Old Name", price=10.0, quantity=5)

    response = client.put(
        f"/products/{created['id']}",
        json={
            "name": "New Name",
            "description": "Updated description",
            "price": 19.99,
            "quantity": 0,
            "available": False,
        },
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 200
    assert response.json() == {
        "id": created["id"],
        "name": "New Name",
        "description": "Updated description",
        "price": 19.99,
        "quantity": 0,
        "available": False,
    }


def test_delete_product_and_repeated_delete() -> None:
    created = _create_sample_product(name="Laptop Stand", price=39.99)

    first_delete = client.delete(f"/products/{created['id']}", headers=AUTH_HEADERS)
    assert first_delete.status_code == 204
    assert first_delete.text == ""

    # Deleting the same product again should return 404
    second_delete = client.delete(f"/products/{created['id']}", headers=AUTH_HEADERS)
    assert second_delete.status_code == 404


def test_unauthorized_requests() -> None:
    created = _create_sample_product(name="Protected Item", price=50.0)
    payload = {"name": "Blocked", "price": 15.0, "quantity": 1}

    # Missing header
    assert client.post("/products", json=payload).status_code == 401
    assert client.put(f"/products/{created['id']}", json=payload).status_code == 401
    assert client.delete(f"/products/{created['id']}").status_code == 401

    # Wrong key
    bad_headers = {"X-API-Key": "wrong-key"}
    assert client.post("/products", json=payload, headers=bad_headers).status_code == 401
    assert (
        client.put(f"/products/{created['id']}", json=payload, headers=bad_headers).status_code
        == 401
    )
    assert client.delete(f"/products/{created['id']}", headers=bad_headers).status_code == 401


def test_query_parameter_filtering_and_limit() -> None:
    _create_sample_product(name="Wireless Mouse", price=25.0, available=True)
    _create_sample_product(name="Wireless Keyboard", price=80.0, available=True)
    _create_sample_product(name="Wired Mouse", price=15.0, available=False)
    _create_sample_product(name="4K Monitor", price=300.0, available=True)

    by_available = client.get("/products", params={"available": True})
    assert by_available.status_code == 200
    assert len(by_available.json()) == 3

    by_price = client.get("/products", params={"min_price": 20, "max_price": 100})
    assert by_price.status_code == 200
    assert [p["name"] for p in by_price.json()] == [
        "Wireless Mouse",
        "Wireless Keyboard",
    ]

    by_search = client.get("/products", params={"search": "mouse"})
    assert by_search.status_code == 200
    assert len(by_search.json()) == 2

    by_limit = client.get("/products", params={"limit": 2})
    assert by_limit.status_code == 200
    assert len(by_limit.json()) == 2


def test_cors_header_for_allowed_origin() -> None:
    response = client.get(
        "/products",
        headers={"Origin": "http://localhost:3000"},
    )
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == "http://localhost:3000"


def test_import_products_from_external_api(monkeypatch: pytest.MonkeyPatch) -> None:
    class FakeResponse:
        def raise_for_status(self) -> None:
            pass

        def json(self) -> dict:
            return {
                "products": [
                    {
                        "title": "Demo Phone",
                        "description": "Fetched from DummyJSON",
                        "price": 499.99,
                        "stock": 12,
                    }
                ]
            }

    monkeypatch.setattr(main.httpx, "get", lambda *args, **kwargs: FakeResponse())

    # Unauthenticated import should fail with 401
    assert client.post("/products/import").status_code == 401

    response = client.post("/products/import?limit=1", headers=AUTH_HEADERS)
    assert response.status_code == 201
    assert response.json() == [
        {
            "id": 1,
            "name": "Demo Phone",
            "description": "Fetched from DummyJSON",
            "price": 499.99,
            "quantity": 12,
            "available": True,
        }
    ]

