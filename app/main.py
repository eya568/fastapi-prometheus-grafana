import random
import socket
import os
import time
from pathlib import Path
from dotenv import load_dotenv
from prometheus_fastapi_instrumentator import Instrumentator
from fastapi.testclient import TestClient
from pydantic import BaseModel
from fastapi import FastAPI, HTTPException, Header
app = FastAPI()
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")
API_KEY = os.getenv("API_KEY")
items_db: dict[int, dict] = {
    1: {"name": "item1", "value": 10.0},
    2: {"name": "item2", "value": 20.0},
}
#instrument(app) attaches the measuring middleware.
#expose(app) creates the /metrics route.
#excluded_handlers stops Prometheus's own scrapes from polluting the stats
Instrumentator(excluded_handlers=["/metrics"]).instrument(app).expose(
    app, include_in_schema=False
)

@app.get("/")
def read_root():
    """Retourne un message de bienvenue."""
    return {"message": "it works!"}


@app.get("/addition")
def addition(a: float, b: float):
    """Additionne deux nombres."""
    return {"result": a + b}


def home():
    """Retourne le message d'accueil."""
    return {"message": "it works!"}


@app.get("/greeting")
def greeting(name: str):
    """Retourne un message avec le nom du PC et son adresse IP."""
    hostname = socket.gethostname()
    ip = "Unavailable"

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    try:
        sock.connect(("8.8.8.8", 80))
        ip = sock.getsockname()[0]
    except OSError:
        pass
    finally:
        sock.close()

    return {
        "message": f"Hello, {name}",
        "developer": "Dev2",
        "hostname": hostname,
        "IP": ip
    }


class Numbers(BaseModel):
    """Représente deux nombres pour une multiplication."""

    a: float
    b: float


@app.post("/multiply")
def multiply(numbers: Numbers):
    """Multiplie deux nombres."""
    return {"result": numbers.a * numbers.b, "developper": "Dev1"}


class DivideRequest(BaseModel):
    """Représente les données nécessaires à une division."""

    a: float
    b: float


@app.post("/divide")
def divide(payload: DivideRequest):
    """Divise deux nombres et empêche la division par zéro."""
    if payload.b == 0:
        raise HTTPException(
            status_code=400,
            detail="Division by zero is not allowed"
        )

    return {"result": payload.a / payload.b}


@app.delete("/remove/{item_id}")
def remove_item(item_id: int):
    """Retourne un message de confirmation de suppression."""
    return {"message": f"Item {item_id} removed"}


class UpdateRequest(BaseModel):
    """Représente les données nécessaires à la modification d'un article."""

    name: str
    value: float


@app.put("/update/{item_id}")
def update_item(item_id: int, payload: UpdateRequest):
    """Met à jour un article dans la base de données en mémoire."""
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")

    items_db[item_id] = {
        "name": payload.name,
        "value": payload.value
    }

    return {"id": item_id, "item": items_db[item_id]}


@app.get("/subtract")
def subtract(a: int, b: int):
    """Soustrait le deuxième nombre du premier."""
    return {"result": a - b}

@app.get("/secure")
def secure_endpoint(api_key: str = Header(...)):
    if not API_KEY:
        raise HTTPException(
            status_code=503,
            detail="API key is not configured"
        )

    if api_key != API_KEY:
        raise HTTPException(
            status_code=401,
            detail="Invalid API Key"
        )

    return {"message": "Access granted"}


@app.get("/demo/unstable")
def unstable(fail_rate: float = 0.2, max_delay: float = 0.5):
    """Endpoint de démonstration : latence aléatoire et erreurs 500 simulées."""
    time.sleep(random.uniform(0, max_delay))
    if random.random() < fail_rate:
        raise HTTPException(status_code=500, detail="Simulated server error")
    return {"status": "ok"}

