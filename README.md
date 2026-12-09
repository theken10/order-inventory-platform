# Order & Inventory Platform

A backend engineering project demonstrating order processing, inventory consistency, idempotent APIs, and automated testing.

## Current scope
- FastAPI REST API
- SQLAlchemy persistence layer
- Product and inventory management
- Transaction-safe order placement
- Idempotency-key handling
- Automated tests
- Docker-based local development

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `/docs` for the interactive API documentation.

## Status
Initial repository setup. Implementation files will be added in subsequent commits after validation.
