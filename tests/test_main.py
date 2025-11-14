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


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    def override_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()
    app.dependency_overrides[get_db] = override_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


#------------------------- Test Customers -------------------------

def test_create_customer_success(client):
    r = client.post(
        "/api/customers",
        json = {
            "name":"Alice", "email":"alice@test.com", "customer_since":2001
        },
    )
    assert r.status_code == 201
    assert r.json()["email"] == "alice@test.com"

def test_create_customer_failure(client):
    client.post(
        "/api/customers",
        json = {
            "name":"A", "email":"duplicate@test.com", "customer_since":2000
        },
    )
    r = client.post(
        "/api/customers",
        json = {
            "name":"B", "email":"duplicate@test.com", "customer_since":2001
        },
    )
    assert r.status_code == 409

def test_get_customer_success(client):
    client.post(
        "/api/customers",
        json = {
            "id":1, "name":"A", "email":"duplicate@test.com", "customer_since":2000
        },
    )
    r = client.get("/api/customers/1")

    assert r.status_code == 200

def test_get_customer_not_found(client):
    response = client.get("/api/customers/674252785629")
    assert response.status_code == 404


def test_put_customer(client):
    c = client.post(
        "/api/customers",
        json = {
            "name":"old", "email":"old@test.com", "customer_since":2000
        },
    ).json()

    cid = c["id"]
    res = client.put(
        f"/api/customers/{cid}",
        json = {
            "name":"new", "email":"new@test.com", "customer_since":2000
        },
    )
    assert res.status_code == 200
    assert res.json()["email"] =="new@test.com"

def test_put_customer_fail(client):
    c = client.post(
        "/api/customers",
        json = {
            "name":"old", "email":"old@test.com", "customer_since":2000
        },
    ).json()

    cid = c["id"]
    res = client.put(
        f"/api/customers/{cid}",
        json = {
            "name":"new", "email":"notvalidemail", "customer_since":2000
        },
    )
    assert res.status_code == 422
    assert res.json()["email"] =="notvalidemail"

#------------------------- Test Orders -------------------------
