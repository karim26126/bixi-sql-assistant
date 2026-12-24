import anthropic
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic()

SYSTEM_PROMPT = """
Tu réponds en français à une question sur le réseau BIXI, à partir du résultat d'une requête SQL.
Utilise seulement les données fournies. Si le résultat est vide, dis-le clairement.
Réponds en une à trois phrases.
"""


def write_answer(question: str, columns: list[str], rows: list[tuple]) -> str:
    content = f"Question : {question}\nColonnes : {columns}\nLignes : {rows}"
    message = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=1000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": content}],
    )
    return "".join(block.text for block in message.content if block.type == "text").strip()