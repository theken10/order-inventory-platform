from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload
from .models import Order, OrderItem, Product

class InventoryError(Exception):
    pass

class DuplicateSKUError(Exception):
    pass

def create_product(db: Session, *, sku: str, name: str, price_cents: int, stock_quantity: int) -> Product:
    product = Product(sku=sku, name=name, price_cents=price_cents, stock_quantity=stock_quantity)
    db.add(product)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise DuplicateSKUError(sku) from exc
    db.refresh(product)
    return product

def adjust_stock(db: Session, product_id: int, delta: int) -> Product | None:
    condition = Product.id == product_id
    if delta < 0:
        condition = condition & (Product.stock_quantity >= -delta)
    result = db.execute(update(Product).where(condition).values(stock_quantity=Product.stock_quantity + delta))
    if result.rowcount == 0:
        if db.get(Product, product_id) is None:
            return None
        raise InventoryError("Stock cannot become negative")
    db.commit()
    return db.get(Product, product_id)

def place_order(db: Session, idempotency_key: str, lines: list[dict]) -> Order:
    existing = db.scalar(select(Order).where(Order.idempotency_key == idempotency_key).options(selectinload(Order.items)))
    if existing:
        return existing
    quantities: dict[int, int] = {}
    for line in lines:
        quantities[line["product_id"]] = quantities.get(line["product_id"], 0) + line["quantity"]
    try:
        total = 0
        snapshots: list[tuple[Product, int]] = []
        for product_id, quantity in sorted(quantities.items()):
            result = db.execute(update(Product).where(Product.id == product_id, Product.stock_quantity >= quantity).values(stock_quantity=Product.stock_quantity - quantity))
            if result.rowcount != 1:
                raise InventoryError(f"Product {product_id} does not exist or has insufficient stock")
            product = db.get(Product, product_id)
            snapshots.append((product, quantity))
            total += product.price_cents * quantity
        order = Order(idempotency_key=idempotency_key, status="PLACED", total_cents=total)
        db.add(order)
        db.flush()
        for product, quantity in snapshots:
            db.add(OrderItem(order_id=order.id, product_id=product.id, quantity=quantity, unit_price_cents=product.price_cents))
        db.commit()
    except Exception:
        db.rollback()
        raise
    return db.scalar(select(Order).where(Order.id == order.id).options(selectinload(Order.items)))

def get_order(db: Session, order_id: int) -> Order | None:
    return db.scalar(select(Order).where(Order.id == order_id).options(selectinload(Order.items)))
