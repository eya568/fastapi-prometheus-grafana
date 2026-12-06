import pytest
from fastapi.testclient import TestClient
from app.main import app, home, items_db, greeting
client = TestClient(app)


def test_subtract():
    response = client.get("/subtract?a=10&b=4")

    assert response.status_code == 200
    assert response.json() == {"result": 6}


client = TestClient(app)


# Réinitialiser la base de données avant chaque test
@pytest.fixture(autouse=True)
def reset_items_db():
    items_db.clear()
    items_db.update({
        1: {"name": "item1", "value": 10.0},
        2: {"name": "item2", "value": 20.0},
    })


# ---------- GET / ----------

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "it works!"}


def test_home():
    assert home() == {"message": "it works!"}


# ---------- GET /addition ----------

def test_addition():
    response = client.get("/addition?a=5&b=3")
    assert response.status_code == 200
    assert response.json() == {"result": 8}


def test_addition_invalid_input():
    response = client.get("/addition?a=abc&b=3")
    assert response.status_code == 422


def test_greeting(monkeypatch):
    monkeypatch.setattr("app.main.socket.gethostname", lambda: "test-pc")

    class FakeSocket:
        def connect(self, address):
            pass

        def getsockname(self):
            return ("192.168.1.10", 12345)

        def close(self):
            pass

    monkeypatch.setattr("app.main.socket.socket", lambda *args, **kwargs: FakeSocket())

    result = greeting("Eya")

    assert result["message"] == "Hello, Eya"
    assert result["hostname"] == "test-pc"
    assert result["IP"] == "192.168.1.10"
# ---------- POST /multiply ----------

def test_multiply():
    response = client.post("/multiply", json={"a": 4, "b": 5})

    assert response.status_code == 200
    assert response.json() == {
        "result": 20,
        "developper": "Dev1"
    }


def test_multiply_invalid_input():
    response = client.post("/multiply", json={"a": "abc", "b": 5})
    assert response.status_code == 422


# ---------- POST /divide ----------

def test_divide():
    response = client.post("/divide", json={"a": 10, "b": 2})

    assert response.status_code == 200
    assert response.json() == {"result": 5}


def test_divide_by_zero():
    response = client.post("/divide", json={"a": 10, "b": 0})

    assert response.status_code == 400
    assert response.json() == {
        "detail": "Division by zero is not allowed"
    }


# ---------- DELETE /remove/{id} ----------

def test_remove_item():
    response = client.delete("/remove/5")

    assert response.status_code == 200
    assert response.json() == {"message": "Item 5 removed"}


def test_remove_invalid_id():
    response = client.delete("/remove/abc")
    assert response.status_code == 422


# ---------- PUT /update/{id} ----------

def test_update_item():
    response = client.put(
        "/update/1",
        json={"name": "new_item", "value": 50}
    )

    assert response.status_code == 200
    assert response.json() == {
        "id": 1,
        "item": {"name": "new_item", "value": 50}
    }


def test_update_item_not_found():
    response = client.put(
        "/update/99",
        json={"name": "unknown", "value": 30}
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Item not found"}


def test_update_invalid_data():
    response = client.put(
        "/update/1",
        json={"name": "item", "value": "abc"}
    )

    assert response.status_code == 422


# ---------- GET /subtract ----------

def test_subtract():
    response = client.get("/subtract?a=10&b=4")
    assert response.status_code == 200
    assert response.json() == {"result": 6}


def test_subtract_negative_result():
    response = client.get("/subtract?a=3&b=10")
    assert response.status_code == 200
    assert response.json() == {"result": -7}


def test_subtract_zero():
    response = client.get("/subtract?a=5&b=5")
    assert response.status_code == 200
    assert response.json() == {"result": 0}


def test_subtract_negative_numbers():
    response = client.get("/subtract?a=-5&b=-3")
    assert response.status_code == 200
    assert response.json() == {"result": -2}


def test_subtract_invalid_input():
    response = client.get("/subtract?a=abc&b=3")
    assert response.status_code == 422

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "it works!"}

def test_unstable_ok():
    response = client.get("/demo/unstable?fail_rate=0&max_delay=0")
    assert response.status_code == 200


def test_unstable_error():
    response = client.get("/demo/unstable?fail_rate=1&max_delay=0")
    assert response.status_code == 500