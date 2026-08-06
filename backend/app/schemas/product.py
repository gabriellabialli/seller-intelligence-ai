from typing import Optional
from pydantic import BaseModel
from datetime import datetime


class ProductCreate(BaseModel):
    title: str
    description: Optional[str] = None
    price: float
    sku: Optional[str] = None


class ProductUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    sku: Optional[str] = None


class ProductRead(ProductCreate):
    id: int
    owner_id: int
    created_at: datetime

    class Config:
        from_attributes = True