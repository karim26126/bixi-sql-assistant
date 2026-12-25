import json
from datetime import datetime, timezone
from pathlib import Path

LOG_PATH = Path("logs/questions.jsonl")


def log_question(question: str, sql: str | None, error: str | None, duration_s: float) -> None:
    LOG_PATH.parent.mkdir(exist_ok=True)
    entry = {
        "asked_at": datetime.now(timezone.utc).isoformat(),
        "question": question,
        "sql": sql,
        "error": error,
        "duration_s": round(duration_s, 2),
    }
    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")