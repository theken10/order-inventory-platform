# Order & Inventory Platform

A backend engineering project demonstrating product catalog management, transactional order placement, inventory consistency, and idempotent API design.

## Features
- FastAPI REST API with interactive OpenAPI documentation
- SQLAlchemy 2.x persistence models
- Product creation, listing, and lookup
- Atomic inventory adjustments with non-negative stock protection
- Transactional order placement with rollback on insufficient stock
- Idempotency keys to protect clients from duplicate order submission
- PostgreSQL via Docker Compose; SQLite for lightweight local development
- Pytest API tests and GitHub Actions CI

## Architecture
```text
HTTP Client
    |
 FastAPI routes
    |
 Service layer (order + inventory rules)
    |
 SQLAlchemy ORM
    |
 PostgreSQL / SQLite
```

## Run locally (SQLite)
Requires Python 3.12+.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs for Swagger UI.

## Run with PostgreSQL
```bash
docker compose up --build
```

The API is available at http://localhost:8000.

## API overview
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/api/v1/products` | Create product |
| GET | `/api/v1/products` | List products |
| GET | `/api/v1/products/{id}` | Get a product |
| PATCH | `/api/v1/products/{id}/stock` | Adjust stock |
| POST | `/api/v1/orders` | Place an order |
| GET | `/api/v1/orders/{id}` | Retrieve an order |

### Example: create a product
```json
{
  "sku": "KB-001",
  "name": "Mechanical Keyboard",
  "price_cents": 7999,
  "stock_quantity": 25
}
```

### Example: place an order
Send `POST /api/v1/orders` with an `Idempotency-Key` header (at least 8 characters):

```json
{
  "items": [
    {"product_id": 1, "quantity": 2}
  ]
}
```

Prices are stored as integer cents to avoid floating-point currency rounding.

## Engineering decisions
- **Atomic stock updates:** inventory decrements are conditional SQL UPDATE statements, preventing stock from becoming negative during competing requests.
- **Transaction boundary:** inventory changes and order records are committed together; exceptions roll back the transaction.
- **Idempotency:** an order key is unique, so retrying a successful request returns the existing order rather than decrementing inventory twice.
- **Stable pricing:** each order item stores a unit-price snapshot so later product price changes do not rewrite historical order totals.

## Tests
```bash
pytest -q
```

The test suite covers health checks, product creation, duplicate SKUs, successful orders, insufficient stock rollback, and duplicate request protection.

## Current limitations / next improvements
- Add authentication and authorization.
- Store and validate request-body fingerprints for idempotency-key reuse.
- Add pagination, structured logging, and metrics.
- Add database migrations (Alembic) instead of relying on create_all.
- Add PostgreSQL integration and concurrency tests.

## Tech stack
Python, FastAPI, SQLAlchemy, Pydantic, PostgreSQL, SQLite, Pytest, Docker, GitHub Actions.
