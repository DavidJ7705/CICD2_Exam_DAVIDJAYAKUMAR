import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker
from app.main import app, get_db 
from app.models import Base

engine = create_engine(
    "sqlite+pysqlite://",
    poolclass=StaticPool,
    connect_args={"check_same_thread":False}
)
TestingSessionLocal = sessionmaker(bind=engine, expire_on_commit=False)

@event.listens_for(engine,"connect")
def enable_fk(dbapi_conn, _):
    dbapi_conn.execute("PRAGMA foreign_keys=ON")


