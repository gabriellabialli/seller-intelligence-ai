from typing import Optional
from pydantic import BaseModel


class ProductBase(BaseModel):
    title: str
    sku: str
    price: float
    description: Optional[str] = None


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    title: Optional[str] = None
    sku: Optional[str] = None
    price: Optional[float] = None
    description: Optional[str] = None


class ProductRead(ProductBase):
    id: int
    owner_id: Optional[int] = None

    class Config:
        from_attributes = True  