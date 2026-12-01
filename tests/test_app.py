import os

import pytest


@pytest.fixture()
def client(tmp_path, monkeypatch):
    if not os.getenv("DATABASE_URL"):
        monkeypatch.setenv("SQLITE_PATH", str(tmp_path / "test.db"))
    from app import create_app

    return create_app().test_client()


def test_healthz(client):
    assert client.get("/healthz").get_json() == {"status": "ok"}


def test_readyz(client):
    assert client.get("/readyz").status_code == 200


def test_list_products_seeded(client):
    products = client.get("/api/products").get_json()
    assert len(products) >= 3


def test_create_and_get_product(client):
    res = client.post("/api/products", json={"name": "Mouse", "price": 590})
    assert res.status_code == 201
    pid = res.get_json()["id"]
    assert client.get(f"/api/products/{pid}").get_json()["name"] == "Mouse"


def test_create_product_validation(client):
    assert client.post("/api/products", json={"name": "", "price": 1}).status_code == 400
    assert client.post("/api/products", json={"name": "X", "price": -1}).status_code == 400


def test_not_found(client):
    assert client.get("/api/products/999999").status_code == 404


def test_metrics(client):
    client.get("/healthz")
    body = client.get("/metrics").get_data(as_text=True)
    assert "http_requests_total" in body


def test_header_version(client):
    from app import APP_VERSION

    assert client.get("/readyz").headers["X-App-Version"] == APP_VERSION
