import anthropic
from dotenv import load_dotenv
from functools import cache
from run_query import run_query

load_dotenv()

client = anthropic.Anthropic()

SYSTEM_PROMPT = """
Tu traduis des questions sur le réseau BIXI en SQL PostgreSQL.

Schéma de la base :
CREATE TABLE stations (
    station_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    borough TEXT,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL
);

CREATE TABLE trips(
    trip_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    start_station_id INTEGER NOT NULL REFERENCES stations(station_id),
    end_station_id INTEGER REFERENCES stations(station_id),
    started_at TIMESTAMPTZ NOT NULL,
    ended_at TIMESTAMPTZ
);

Les dates sont stockées en UTC. Les questions portent sur l'heure de Montréal :
convertis toujours avec AT TIME ZONE 'America/Toronto' avant d'extraire une date,
un mois, un jour ou une heure, et avant de filtrer sur une période.
Réponds uniquement avec une seule requête SELECT, sans explication ni bloc de code.
"""

@cache
def build_system_prompt() -> str:
    """Ajoute au prompt les noms exacts des arrondissements, lus dans la base."""
    _, rows = run_query(
        "SELECT DISTINCT borough FROM stations WHERE borough IS NOT NULL ORDER BY borough"
    )
    names = "\n".join(f"- {row[0]}" for row in rows)
    return (
        f"{SYSTEM_PROMPT}\n"
        "Valeurs possibles de stations.borough (arrondissements et villes), à recopier exactement :\n"
        f"{names}"
    )


def clean_sql(text: str) -> str:
    """Retire les balises de bloc de code que le modèle ajoute parfois."""
    text = text.strip()
    if text.startswith("```"):
        text = text.removeprefix("```sql").removeprefix("```").removesuffix("```")
    return text.strip()


def generate_sql(question: str) -> str:
    message = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=2000,
        system=build_system_prompt(),
        messages=[{"role": "user", "content": question}],
    )
    text = "".join(block.text for block in message.content if block.type == "text")
    return clean_sql(text)




if __name__ == "__main__":
    print(generate_sql("Combien de trajets ont été faits en juillet 2025 ?"))