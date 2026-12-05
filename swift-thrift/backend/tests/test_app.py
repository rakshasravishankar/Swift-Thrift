from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
ITEM = {"name": "Jacket", "category": "clothing", "source": "Goodwill", "cost": 800, "acquired": "2026-01-01"}
SALE = {"platform": "eBay", "price": 4000, "fees": 530, "shipping_charged": 700,
        "shipping_paid": 900, "supplies": 50, "sold": "2026-02-01"}


def auth(email):
    r = client.post("/api/register", json={"email": email, "password": "password123"})
    return {"Authorization": f"Bearer {r.json()['token']}"}


def test_sale_and_return_profit():
    h = auth("a@x.com")
    item = client.post("/api/items", json=ITEM, headers=h).json()
    url = f"/api/items/{item['id']}"
    assert client.post(f"{url}/sale", json=SALE, headers=h).json()["profit"] == 2420
    assert client.get("/api/dashboard", headers=h).json()["category"][0]["sell_through"] == 1
    assert client.post(f"{url}/return", headers=h).json()["profit"] == -950
    dash = client.get("/api/dashboard", headers=h).json()
    assert (dash["profit"], dash["unsold_cost"]) == (-950, 800)


def test_users_cannot_touch_each_others_items():
    a, b = auth("b@x.com"), auth("c@x.com")
    item = client.post("/api/items", json=ITEM, headers=a).json()
    assert client.delete(f"/api/items/{item['id']}", headers=b).status_code == 404
    assert client.get("/api/items", headers=b).json() == []
    assert client.get("/api/items").status_code == 401


def test_csv_import_is_all_or_nothing_and_export_works():
    h = auth("d@x.com")
    head = "name,category,source,cost,acquired\n"
    bad = head + "Lamp,home,Yard sale,3.50,2026-01-01\nBook,books,Library,abc,2026-01-01\n"
    assert client.post("/api/import", files={"file": ("a.csv", bad)}, headers=h).status_code == 422
    assert client.get("/api/items", headers=h).json() == []
    good = head + "=Lamp,home,Yard sale,3.50,2026-01-01\n"
    assert client.post("/api/import", files={"file": ("a.csv", good)}, headers=h).json() == {"imported": 1}
    assert "'=Lamp,home,Yard sale,3.50" in client.get("/api/export.csv", headers=h).text


def test_photo_type_is_checked():
    h = auth("e@x.com")
    item = client.post("/api/items", json=ITEM, headers=h).json()
    url = f"/api/items/{item['id']}/photo"
    assert client.post(url, files={"file": ("x.png", b"<html>")}, headers=h).status_code == 415
    assert client.post(url, files={"file": ("x.png", b"\x89PNG\r\n\x1a\n123")}, headers=h).status_code == 200
