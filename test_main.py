from fastapi.testclient import TestClient
from main import app, APP_NAME
from generate_sql import clean_sql

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "OK"}


def test_ask_question(monkeypatch):
    monkeypatch.setattr("main.generate_sql", lambda question: "SELECT 42 AS nb")
    monkeypatch.setattr("main.run_query", lambda sql: (["nb"], [(42,)]))
    monkeypatch.setattr("main.write_answer", lambda question, columns, rows: "Il y en a 42.")
    monkeypatch.setattr("main.log_question", lambda *args: None)

    response = client.post("/ask", json={"text": "Combien de trajets en juillet ?"})

    assert response.status_code == 200
    assert response.json() == {
        "answer": "Il y en a 42.",
        "sql": "SELECT 42 AS nb",
        "columns": ["nb"],
        "rows": [[42]],
    }

def test_ask_question_vide():
    response = client.post("/ask", json={"text": ""})
    assert response.status_code == 422

def test_ask_question_rempli_espaces():
    response = client.post("/ask", json={"text": "     "})
    assert response.status_code == 422


def test_retire_les_balises():
    assert clean_sql("```sql\nSELECT 1\n```") == "SELECT 1"


def test_sql_sans_balises_inchange():
    assert clean_sql("SELECT 1") == "SELECT 1"