"""Product Management REST API — Topic 2.1 (FastAPI & REST APIs).

Run:
    $env:PRODUCT_API_KEY = "dev-local-key"   # PowerShell
    uvicorn main:app --reload
Open http://127.0.0.1:8000/docs
"""

import os

import httpx
from fastapi import Depends, FastAPI, HTTPException, Query, Response, Security
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field, field_validator

# 1. App setup
app = FastAPI(title="Product Management API")

# 2. CORS — tells browsers which frontend URLs can call this API (NOT auth)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "X-API-Key"],
)

# 3. Pydantic models (request & response validation)
class ProductInput(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str | None = None
    price: float = Field(gt=0)      # must be > 0
    quantity: int = Field(ge=0)     # must be >= 0
    available: bool = True

    @field_validator("name")
    @classmethod
    def check_not_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("name must not be blank")
        return value


class Product(ProductInput):
    id: int  # added by the server


# 4. In-memory storage (resets when the server restarts)
products: dict[int, dict] = {}
next_id = 1

# 5. API key auth dependency (loaded from environment variable)
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def check_api_key(key: str | None = Security(api_key_header)) -> None:
    expected = os.getenv("PRODUCT_API_KEY")
    if not expected:
        raise HTTPException(status_code=500, detail="Set PRODUCT_API_KEY env var")
    if key != expected:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


# 6. Health check
@app.get("/health")
def health_check() -> dict:
    return {"status": "ok"}


# 7. CRUD endpoints
@app.post("/products", response_model=Product, status_code=201)
def create_product(item: ProductInput, _=Depends(check_api_key)) -> dict:
    global next_id
    product = {"id": next_id, **item.model_dump()}
    products[next_id] = product
    next_id += 1
    return product


@app.post("/products/import", response_model=list[Product], status_code=201)
def import_products(
    limit: int = Query(default=5, ge=1, le=20),
    _=Depends(check_api_key),
) -> list[dict]:
    """Fetch real products from the free DummyJSON API and save them in memory."""
    global next_id
    try:
        res = httpx.get(
            "https://dummyjson.com/products",
            params={"limit": limit},
            timeout=10,
        )
        res.raise_for_status()
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"External API error: {exc}")

    added = []
    for raw in res.json().get("products", []):
        product = {
            "id": next_id,
            "name": raw["title"],
            "description": raw.get("description"),
            "price": float(raw["price"]),
            "quantity": int(raw["stock"]),
            "available": raw["stock"] > 0,
        }
        products[next_id] = product
        added.append(product)
        next_id += 1
    return added


@app.get("/products", response_model=list[Product])
def list_products(
    available: bool | None = None,
    min_price: float | None = Query(default=None, ge=0),
    max_price: float | None = Query(default=None, ge=0),
    search: str | None = None,
    limit: int = Query(default=50, ge=1, le=100),
) -> list[dict]:
    items = list(products.values())
    if available is not None:
        items = [p for p in items if p["available"] is available]
    if min_price is not None:
        items = [p for p in items if p["price"] >= min_price]
    if max_price is not None:
        items = [p for p in items if p["price"] <= max_price]
    if search:
        items = [p for p in items if search.lower() in p["name"].lower()]
    return items[:limit]


@app.get("/products/{product_id}", response_model=Product)
def get_product(product_id: int) -> dict:
    if product_id not in products:
        raise HTTPException(status_code=404, detail=f"Product with id {product_id} not found.")
    return products[product_id]


@app.put("/products/{product_id}", response_model=Product)
def update_product(
    product_id: int,
    item: ProductInput,
    _=Depends(check_api_key),
) -> dict:
    if product_id not in products:
        raise HTTPException(status_code=404, detail=f"Product with id {product_id} not found.")
    products[product_id] = {"id": product_id, **item.model_dump()}
    return products[product_id]


@app.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: int, _=Depends(check_api_key)) -> Response:
    if product_id not in products:
        raise HTTPException(status_code=404, detail=f"Product with id {product_id} not found.")
    del products[product_id]
    return Response(status_code=204)
