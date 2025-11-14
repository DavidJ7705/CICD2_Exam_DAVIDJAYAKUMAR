from typing import Annotated, Optional, List
from pydantic import BaseModel, EmailStr, Field, StringConstraints, ConfigDict#, constr, conint

class CustomerBase(BaseModel):
    name: str = Field(..., min_length = 1, max_length = 100)
    email: EmailStr
    customer_since: int = Field(..., ge=2000, le = 2100)

class CustomerCreate(CustomerBase):
    pass

class CustomerUpdate(BaseModel):
    name: str | None = Field(None, min_length = 1, max_length = 100)
    email: EmailStr | None=None
    customer_since: int | None = Field(..., ge=2000, le = 2100)

class CustomerRead(CustomerBase):
    id: int

    model_config = ConfigDict(from_attributes = True)

class OrderBase(BaseModel):
    order_number:str = Field(..., min_length=3, max_length = 20)
    total_cents: int = Field(..., ge=1, le = 1_000_000)
    customer_id: int

class OrderCreate(OrderBase):
    pass

class OrderRead(OrderBase):
    id:int
    
    model_config = ConfigDict(from_attributes = True)
