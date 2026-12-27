import os

from validate_sql import validate_sql
import psycopg
from dotenv import load_dotenv

load_dotenv()

MAX_ROWS = 100


def limit_rows(sql: str) -> str:
    """Enveloppe la requête pour que la base ne renvoie jamais plus de MAX_ROWS lignes."""
    return f"SELECT * FROM (\n{sql.strip().rstrip(';')}\n) AS resultat LIMIT {MAX_ROWS}"


def run_query(sql: str) -> tuple[list[str], list[tuple]]:
    """Valide une requête, l'exécute en lecture seule et renvoie les colonnes et les lignes."""
    validate_sql(sql)
    with psycopg.connect(
        host="127.0.0.1",
        port=5432,
        dbname="bixi",
        user="bixi_reader",
        password=os.getenv("READER_PASSWORD"),
    ) as conn:
        with conn.cursor() as cur:
            cur.execute(limit_rows(sql))
            columns = [col.name for col in cur.description]
            rows = cur.fetchall()
    return columns, rows


if __name__ == "__main__":
    print(run_query("SELECT name, borough FROM stations LIMIT 3"))
