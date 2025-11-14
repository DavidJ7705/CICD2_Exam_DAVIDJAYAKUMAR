from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, ForeignKey, UniqueConstraint

class Base(DeclarativeBase):
    pass

class CustomerDB(Base):
    __tablename__ = "customers"
    id: Mapped[int] = mapped_column(Integer, primary_key = True, index = True)
    name: Mapped[str] = mapped_column(String(100), nullable = False)
    email: Mapped[str] = mapped_column(String, unique = True, nullable = False)
    customer_since: Mapped[int] = mapped_column(Integer, index = True)

    orders: Mapped[list["OrderDB"]] = relationship(
        back_populates = "customer",cascade = "all, delete-orphan"
    )

class OrderDB(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(Integer, primary_key = True, index = True)
    order_number: Mapped[str] = mapped_column(String, unique = True, nullable = False)
    total_cents: Mapped[int] = mapped_column(Integer, nullable = False)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"), nullable = False)

    customer: Mapped["CustomerDB"] = relationship(
        back_populates = "orders"
    )

