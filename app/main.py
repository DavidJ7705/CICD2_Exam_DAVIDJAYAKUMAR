# app/main.py
from typing import Optional

from contextlib import asynccontextmanager
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import engine, SessionLocal
from app.models import Base, CustomerDB, OrderDB
from app.schemas import (
    CustomerBase, CustomerCreate, CustomerUpdate, CustomerRead,
    OrderCreate, OrderRead
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables on startup (dev/exam). Prefer Alembic in production.
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(lifespan=lifespan)

def get_db():
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except:
        db.rollback()
        raise
    finally:
        db.close()


def commit_or_rollback(db:Session, err_msg:str):
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code =409, detail = err_msg)

# ---- Health ----
@app.get("/health")
def health():
    return {"status": "ok"}


#------------------------- Customers -------------------------

@app.post("/api/customers", response_model = CustomerRead, status_code = 201)
def create_customer(customer:CustomerCreate, db:Session= Depends(get_db)):
    if db.query(CustomerDB).filter(CustomerDB.email == customer.email).first():
        raise HTTPException(status_code = 409, detail = "Email already exists")

    new_cust = CustomerDB(**customer.model_dump())
    db.add(new_cust)
    commit_or_rollback(db, "Conflict creating a customer")
    db.refresh(new_cust)
    return new_cust

@app.get("/api/customers", response_model = list[CustomerRead])
def list_customers(db: Session = Depends(get_db)):
    return db.query(CustomerDB).all()

@app.get("/api/customers/{id}", response_model = CustomerRead)
def get_customer(id:int, db: Session = Depends(get_db)):
    cust = db.get(CustomerDB,id)
    if not cust:
        raise HTTPException(status_code = 404, detail = "Customer not found")
    return cust

@app.put("/api/customers/{id}", response_model = CustomerRead)
def replace_customer(id:int, update: CustomerCreate, db: Session =Depends(get_db)):
    cust = db.get(CustomerDB,id)
    if not cust:
        raise HTTPException(status_code = 404, detail = "Customer not found")

    existing= db.query(CustomerDB).filter(
        CustomerDB.email == update.email,(CustomerDB.id != id)
    ).first()
    if existing:
        raise HTTPException(status_code = 409, detail = "Email already exists")

    for key, value in update.model_dump().items():
        setattr(cust, key, value)

    commit_or_rollback(db, "conflict replacing user")
    db.refresh(cust)
    return cust

@app.patch("/api/customers/{id}", response_model = CustomerRead)
def update_customer(id:int, patch: CustomerUpdate, db: Session =Depends(get_db)):
    cust = db.get(CustomerDB,id)
    if not cust:
        raise HTTPException(status_code = 404, detail = "Customer not found")

    if patch.email:
        existing= db.query(CustomerDB).filter(
            CustomerDB.email == patch.email,(CustomerDB.id != id)
        ).first()
        if existing:
            raise HTTPException(status_code = 409, detail = "Email already exists")

    for key, value in patch.model_dump(exclude_unset=True).items():
        setattr(cust, key, value)

    commit_or_rollback(db, "conflict replacing user")
    db.refresh(cust)
    return cust

@app.delete("/api/customers/{id}", status_code=204)
def delete_customer(id:int, db: Session =Depends(get_db)):
    cust = db.get(CustomerDB,id)
    if not cust:
        raise HTTPException(status_code = 404, detail = "Customer not found")

    db.delete(cust)
    db.commit()
    return


#------------------------- Orders -------------------------

@app.post("/api/orders", response_model = OrderRead, status_code = 201)
def create_order(order:OrderCreate, db:Session= Depends(get_db)):
    cust = db.get(CustomerDB,order.customer_id)
    if not cust:
        raise HTTPException(status_code = 404, detail = "Customer not found")

    if db.query(OrderDB).filter(OrderDB.order_number == order.order_number).first():
        raise HTTPException(status_code = 409, detail = "Order Num already exists")

    new_order = OrderDB(**order.model_dump())
    db.add(new_order)
    commit_or_rollback(db, "Conflict creating order")
    db.refresh(new_order)
    return new_order


@app.get("/api/orders", response_model = list[OrderRead])
def list_orders(db: Session = Depends(get_db)):
    return db.query(OrderDB).all()

@app.get("/api/orders/{id}", response_model = OrderRead)
def get_order(id:int, db: Session = Depends(get_db)):
    order = db.get(OrderDB,id)
    if not order:
        raise HTTPException(status_code = 404, detail = "Order not found")
    return order