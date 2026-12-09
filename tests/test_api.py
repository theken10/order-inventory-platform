def create_product(client, sku="SKU-001", stock=10):
    response = client.post("/api/v1/products", json={"sku": sku, "name": "Keyboard", "price_cents": 2500, "stock_quantity": stock})
    assert response.status_code == 201
    return response.json()

def test_health_endpoint(client):
    assert client.get("/health").json() == {"status": "ok"}

def test_create_and_list_products(client):
    product = create_product(client)
    assert product["stock_quantity"] == 10
    assert len(client.get("/api/v1/products").json()) == 1

def test_duplicate_sku_returns_conflict(client):
    create_product(client)
    response = client.post("/api/v1/products", json={"sku": "SKU-001", "name": "Other", "price_cents": 1, "stock_quantity": 1})
    assert response.status_code == 409

def test_order_decrements_stock_and_records_price(client):
    product = create_product(client)
    payload = {"items": [{"product_id": product["id"], "quantity": 2}]}
    response = client.post("/api/v1/orders", json=payload, headers={"Idempotency-Key": "order-key-0001"})
    assert response.status_code == 201
    assert response.json()["total_cents"] == 5000
    assert client.get(f"/api/v1/products/{product['id']}").json()["stock_quantity"] == 8

def test_insufficient_stock_does_not_create_partial_order(client):
    product = create_product(client, stock=1)
    payload = {"items": [{"product_id": product["id"], "quantity": 2}]}
    response = client.post("/api/v1/orders", json=payload, headers={"Idempotency-Key": "order-key-0002"})
    assert response.status_code == 409
    assert client.get(f"/api/v1/products/{product['id']}").json()["stock_quantity"] == 1

def test_idempotency_key_prevents_duplicate_order(client):
    product = create_product(client)
    payload = {"items": [{"product_id": product["id"], "quantity": 1}]}
    headers = {"Idempotency-Key": "order-key-0003"}
    first = client.post("/api/v1/orders", json=payload, headers=headers)
    second = client.post("/api/v1/orders", json=payload, headers=headers)
    assert first.status_code == second.status_code == 201
    assert first.json()["id"] == second.json()["id"]
    assert client.get(f"/api/v1/products/{product['id']}").json()["stock_quantity"] == 9
