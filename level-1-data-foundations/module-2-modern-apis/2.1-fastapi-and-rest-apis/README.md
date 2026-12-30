# Topic 2.1 — FastAPI & REST APIs

**Module:** Modern APIs  
**Level:** 1 — Data Foundations  
**Member:** Deep Nikhil Raj

---

## Project Overview

A beginner-friendly **Product Management REST API** built with **FastAPI**, **Pydantic v2**, and **Uvicorn** using an in-memory Python dictionary for storage.

Supports creating, reading, updating, deleting, filtering, and limiting product records with strict input validation, API-key authentication via dependency injection, CORS middleware, interactive Swagger UI testing, and automated `pytest` tests.

---

## Learning Objectives

- Set up a FastAPI application and run it with Uvicorn
- Design REST endpoints using appropriate HTTP methods (`GET`, `POST`, `PUT`, `DELETE`)
- Validate inputs and outputs with Pydantic v2 (`BaseModel`, `Field`, `@field_validator`)
- Use path parameters (`/products/{product_id}`) and query parameters (`available`, `min_price`, `max_price`, `search`, `limit`)
- Return accurate HTTP status codes (`200`, `201`, `204`, `401`, `404`, `422`)
- Protect write endpoints with `Depends()` and environment-based API-key authentication
- Configure `CORSMiddleware` safely for a specific local frontend origin
- Test endpoints using Swagger UI (`/docs`) and automated tests (`pytest` + `TestClient`)

---

## Technologies Used

- **Python** 3.12+ *(100% compatible with Python 3.12 and tested locally on Python 3.14.6)*
- **FastAPI** — REST API framework and automatic OpenAPI / Swagger UI generation
- **Pydantic v2** — data validation and serialization
- **Uvicorn** — ASGI server for running FastAPI locally
- **pytest** & **httpx** — automated endpoint testing via `TestClient`

---

## Project Structure

```text
2.1-fastapi-and-rest-apis/
├── main.py            # FastAPI app, models, auth dependency, CORS, and CRUD routes
├── test_main.py       # Automated pytest suite covering all CRUD, auth, and error cases
├── requirements.txt   # Project dependencies
├── .env.example       # Sample environment variable configuration (no real secrets)
├── .gitignore         # Ignores virtualenvs, caches, and .env
└── README.md          # Project documentation
```

---

## Setup & Running Locally

### 1. Create and activate a virtual environment

```powershell
# Using Python 3.12 (recommended if installed)
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1

# Or using Conda for Python 3.12
conda create -n fastapi312 python=3.12 -y
conda activate fastapi312
```

### 2. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 3. Set the API key environment variable

```powershell
# PowerShell
$env:PRODUCT_API_KEY = "dev-local-key"

# Bash / WSL
export PRODUCT_API_KEY="dev-local-key"
```

### 4. Start the server

```powershell
uvicorn main:app --reload
```

Open interactive Swagger UI at: <http://127.0.0.1:8000/docs>  
Click **Authorize**, enter your `PRODUCT_API_KEY` value in the `X-API-Key` field, and test every endpoint.

---

## API Endpoints

| Method | Endpoint | Auth Required | Success Status | Purpose |
|---|---|---|---|---|
| `GET` | `/health` | No | `200 OK` | Check server health |
| `POST` | `/products` | Yes (`X-API-Key`) | `201 Created` | Create a new product |
| `POST` | `/products/import` | Yes (`X-API-Key`) | `201 Created` | Import real sample products from DummyJSON (`limit=1..20`) |
| `GET` | `/products` | No | `200 OK` | List products (supports `available`, `min_price`, `max_price`, `search`, `limit`) |
| `GET` | `/products/{product_id}` | No | `200 OK` | Retrieve a single product by ID |
| `PUT` | `/products/{product_id}` | Yes (`X-API-Key`) | `200 OK` | Replace an existing product |
| `DELETE` | `/products/{product_id}` | Yes (`X-API-Key`) | `204 No Content` | Delete a product (empty response body) |

### Product Model

| Field | Type | Validation | Default |
|---|---|---|---|
| `id` | `int` | Unique, server-assigned (`>= 1`) | Auto-generated |
| `name` | `str` | Required, non-empty / non-blank, max 120 chars | — |
| `description` | `str \| None` | Optional, max 500 chars | `None` |
| `price` | `float` | Required, `> 0` | — |
| `quantity` | `int` | Required, `>= 0` | — |
| `available` | `bool` | Optional boolean | `True` |

### HTTP Status Codes Used

| Code | Meaning | When it happens |
|---|---|---|
| `200` | OK | Successful `GET` or `PUT` |
| `201` | Created | Successful `POST /products` |
| `204` | No Content | Successful `DELETE /products/{product_id}` (no body) |
| `401` | Unauthorized | Missing or invalid `X-API-Key` on protected endpoints |
| `404` | Not Found | Valid `product_id` integer, but no record exists in memory |
| `422` | Unprocessable Entity | Invalid input type, missing required field, or failed validation rule |

---

## Key Concepts Explained

- **In-memory storage:** `products: dict[int, dict] = {}` uses the unique integer `product_id` as the dictionary key for fast `O(1)` lookup, update, and deletion. Data is cleared whenever the server restarts.
- **404 vs 422:** `422` means the client sent *malformed/invalid data* (e.g., `price: -5`, missing `name`, or `/products/abc` where an `int` is expected). `404` means the request *passed validation*, but no resource with that ID exists (e.g., `/products/999`).
- **Dependency injection & auth:** `Depends(check_api_key)` runs before `POST`, `PUT`, and `DELETE` handlers. If `X-API-Key` is missing or wrong, FastAPI raises `401` immediately and the endpoint code never executes.
- **CORS vs Authentication:** `CORSMiddleware` only tells *browsers* which frontend origins (`http://localhost:3000`, `http://127.0.0.1:3000`) may read responses. Tools like `curl`, Postman, or scripts ignore CORS completely — it does **not** protect endpoints.

---

## Running Automated Tests

```powershell
pytest -v
```

Covers health check, product creation, invalid price/quantity, missing fields, blank names, list/get/update/delete, repeated deletion (`404`), unauthorized access (`401`), query parameter filtering/limit, and CORS headers.

---

## Tasks

- [x] Complete assignment (`main.py`, `test_main.py`, `requirements.txt`, `.gitignore`, `.env.example`)
- [x] Add notes and documentation (`README.md`)
- [x] Submit for review
