import anthropic
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic()

message = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=1000,
    messages=[
        {"role": "user", "content": "Écris une requête SQL qui compte les trajets BIXI de juillet 2025."}
    ],
)

for block in message.content:
    if block.type == "text":
        print(block.text)

print(message.usage)