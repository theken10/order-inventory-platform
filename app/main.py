from fastapi import Depends, FastAPI, Header, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from .database import Base, engine, get_db
from .models import Product
from .schemas import OrderCreate, OrderRead, ProductCreate, ProductRead, StockAdjustment
from .services import DuplicateSKUError, InventoryError, adjust_stock, create_product, get_order, place_order

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Order & Inventory Platform", version="0.1.0", description="Transactional order processing and inventory management API")

@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}

@app.post("/api/v1/products", response_model=ProductRead, status_code=status.HTTP_201_CREATED, tags=["products"])
def add_product(payload: ProductCreate, db: Session = Depends(get_db)):
    try:
        return create_product(db, **payload.model_dump())
    except DuplicateSKUError:
        raise HTTPException(status_code=409, detail="SKU already exists")

@app.get("/api/v1/products", response_model=list[ProductRead], tags=["products"])
def list_products(db: Session = Depends(get_db)):
    return list(db.scalars(select(Product).order_by(Product.id)).all())

@app.get("/api/v1/products/{product_id}", response_model=ProductRead, tags=["products"])
def read_product(product_id: int, db: Session = Depends(get_db)):
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@app.patch("/api/v1/products/{product_id}/stock", response_model=ProductRead, tags=["products"])
def update_stock(product_id: int, payload: StockAdjustment, db: Session = Depends(get_db)):
    try:
        product = adjust_stock(db, product_id, payload.quantity_delta)
    except InventoryError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@app.post("/api/v1/orders", response_model=OrderRead, status_code=status.HTTP_201_CREATED, tags=["orders"])
def create_order(payload: OrderCreate, idempotency_key: str = Header(min_length=8, max_length=128, alias="Idempotency-Key"), db: Session = Depends(get_db)):
    try:
        return place_order(db, idempotency_key, [line.model_dump() for line in payload.items])
    except InventoryError as exc:
        raise HTTPException(status_code=409, detail=str(exc))

@app.get("/api/v1/orders/{order_id}", response_model=OrderRead, tags=["orders"])
def read_order(order_id: int, db: Session = Depends(get_db)):
    order = get_order(db, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order
