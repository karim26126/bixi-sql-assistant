import anthropic
from dotenv import load_dotenv
from functools import cache
from run_query import run_query

load_dotenv()

client = anthropic.Anthropic()

REFUSAL_WORD = "REFUS"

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

La base contient seulement les trajets de 2025. Une période sans année désigne 2025.
Les dates sont stockées en UTC. Les questions portent sur l'heure de Montréal :
convertis toujours avec AT TIME ZONE 'America/Toronto' avant d'extraire une date,
un mois, un jour ou une heure, et avant de filtrer sur une période.

Environ 0,3 % des trajets durent plus de 2 heures, parfois des mois : ce sont des anomalies.
Pour calculer une durée moyenne ou médiane, exclus-les avec ended_at - started_at <= INTERVAL '2 hours'.
Garde-les dans tous les autres calculs.

Réponds uniquement avec une seule requête SELECT, sans explication ni bloc de code.

Exception : n'écris pas de requête dans l'un de ces cas.
- Les tables ne contiennent pas l'information demandée, ou la question ne porte pas sur BIXI.
- La question porte sur une autre année que 2025.
- La question est un jugement ou une opinion, sans mesure précise à calculer.
- On demande de modifier ou de supprimer des données.
Réponds alors par « REFUS : » suivi d'une ou deux phrases en français qui expliquent pourquoi
et, si possible, proposent une question proche à laquelle les données permettent de répondre.
Ne refuse pas une question seulement parce qu'elle est mal écrite ou imprécise :
si une interprétation est nettement plus naturelle que les autres, choisis-la.
"""


class CannotAnswer(Exception):
    """Les données ne permettent pas de répondre. Le message s'adresse à l'utilisateur."""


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


def parse_response(text: str) -> str:
    """Renvoie le SQL de la réponse du modèle, ou lève CannotAnswer s'il a refusé."""
    text = clean_sql(text)
    if text.startswith(REFUSAL_WORD):
        raise CannotAnswer(text.removeprefix(REFUSAL_WORD).lstrip(" :\u00a0"))
    return text


def generate_sql(question: str) -> str:
    """Traduit une question en SQL. Lève CannotAnswer si les données ne permettent pas d'y répondre."""
    message = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=2000,
        system=build_system_prompt(),
        messages=[{"role": "user", "content": question}],
    )
    text = "".join(block.text for block in message.content if block.type == "text")
    return parse_response(text)


if __name__ == "__main__":
    print(generate_sql("Combien de trajets ont été faits en juillet 2025 ?"))