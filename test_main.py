from fastapi.testclient import TestClient
from main import app, APP_NAME

client = TestClient(app)

def test_read_main():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": f"{APP_NAME} fonctionne"}


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "OK"}


def test_ask_question():
    response = client.post("/ask", json={"text": "Quelle est la capitale de la France ?"})
    assert response.status_code == 200
    assert response.json() == {"response": "tu as demandé : Quelle est la capitale de la France ?"}

def test_ask_question_vide():
    response = client.post("/ask", json={"text": ""})
    assert response.status_code == 422

def test_ask_question_rempli_espaces():
    response = client.post("/ask", json={"text": "     "})
    assert response.status_code == 422