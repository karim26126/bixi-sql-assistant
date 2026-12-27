import anthropic
from dotenv import load_dotenv

from run_query import MAX_ROWS

load_dotenv()

client = anthropic.Anthropic()

ROWS_SHOWN = 40

SYSTEM_PROMPT = """
Tu réponds en français à une question sur le réseau BIXI, à partir du résultat d'une requête SQL.
Les données couvrent l'année 2025. Utilise seulement les données fournies.
Réponds en une à trois phrases, en texte simple, sans Markdown.

- Si le résultat est vide, dis-le clairement.
- Si la question était vague, commence par dire l'interprétation que la requête a choisie,
  par exemple « Si on compte les départs, ... ». Ne parle pas de SQL.
- Si on te dit que le résultat est incomplet, préviens l'utilisateur et ne tire aucune
  conclusion générale (total, minimum, maximum) des lignes que tu vois.
"""


def build_content(question: str, sql: str, columns: list[str], rows: list[tuple]) -> str:
    """Rassemble ce que le modèle doit savoir pour rédiger la réponse."""
    content = f"Question : {question}\nRequête : {sql}\nColonnes : {columns}\nLignes : {rows[:ROWS_SHOWN]}"
    if len(rows) >= MAX_ROWS:
        content += f"\nRésultat incomplet : seules les {MAX_ROWS} premières lignes ont été lues."
    elif len(rows) > ROWS_SHOWN:
        content += f"\nRésultat complet : {len(rows)} lignes, dont voici les {ROWS_SHOWN} premières."
    return content


def write_answer(question: str, sql: str, columns: list[str], rows: list[tuple]) -> str:
    message = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=2000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": build_content(question, sql, columns, rows)}],
    )
    answer = "".join(block.text for block in message.content if block.type == "text").strip()
    return answer or "Voici le résultat de la recherche."
