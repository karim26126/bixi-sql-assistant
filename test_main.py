from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_read_main():
    response=client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Assistant BIXI fonctionne"}


def test_health_check():
    response = client.get("/sante")
    assert response.status_code == 200
    assert response.json() == {"status": "OK"}


def test_ask_question():
    response = client.post("/ask", json={"text": "Quelle est la capitale de la France ?"})
    assert response.status_code == 200
    assert response.json() == {"response": "tu as demandé : Quelle est la capitale de la France ?"}