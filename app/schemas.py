from pydantic import BaseModel, ConfigDict, Field

class ProductCreate(BaseModel):
    sku: str = Field(min_length=2, max_length=64)
    name: str = Field(min_length=2, max_length=200)
    price_cents: int = Field(ge=0)
    stock_quantity: int = Field(ge=0)

class ProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    sku: str
    name: str
    price_cents: int
    stock_quantity: int

class StockAdjustment(BaseModel):
    quantity_delta: int = Field(ne=0)

class OrderLineCreate(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0, le=10_000)

class OrderCreate(BaseModel):
    items: list[OrderLineCreate] = Field(min_length=1, max_length=100)

class OrderItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    product_id: int
    quantity: int
    unit_price_cents: int

class OrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: str
    total_cents: int
    items: list[OrderItemRead]
