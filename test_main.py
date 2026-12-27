import pytest
from fastapi.testclient import TestClient
from validate_sql import validate_sql
from generate_sql import CannotAnswer, clean_sql, parse_response
from main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "OK"}


def test_page_accueil():
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_ask_question(monkeypatch):
    monkeypatch.setattr("main.generate_sql", lambda question: "SELECT 42 AS nb")
    monkeypatch.setattr("main.run_query", lambda sql: (["nb"], [(42,)]))
    monkeypatch.setattr("main.write_answer", lambda question, sql, columns, rows: "Il y en a 42.")
    monkeypatch.setattr("main.log_question", lambda *args: None)

    response = client.post("/ask", json={"text": "Combien de trajets en juillet ?"})

    assert response.status_code == 200
    assert response.json() == {
        "answer": "Il y en a 42.",
        "sql": "SELECT 42 AS nb",
        "columns": ["nb"],
        "rows": [[42]],
    }


def test_ask_question_refusee(monkeypatch):
    def refuse(question):
        raise CannotAnswer("Les données ne contiennent pas les prix.")

    monkeypatch.setattr("main.generate_sql", refuse)
    monkeypatch.setattr("main.log_question", lambda *args: None)

    response = client.post("/ask", json={"text": "Combien coûte un casque ?"})

    assert response.status_code == 200
    assert response.json() == {
        "answer": "Les données ne contiennent pas les prix.",
        "sql": None,
        "columns": [],
        "rows": [],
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


def test_un_refus_leve_cannot_answer():
    with pytest.raises(CannotAnswer, match="Pas de prix."):
        parse_response("REFUS : Pas de prix.")

