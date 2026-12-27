import time

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field

from generate_sql import CannotAnswer, generate_sql
from question_log import log_question
from run_query import run_query
from write_answer import write_answer


class Question(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    text: str = Field(title="Question text", min_length=5, max_length=500)


app = FastAPI()


@app.get("/", include_in_schema=False)
def home():
    return FileResponse("index.html")


@app.get("/health")
async def health_check():
    return {"status": "OK"}


@app.post("/ask")
def ask_question(question: Question):
    start = time.perf_counter()
    sql = None
    error = None
    try:
        sql = generate_sql(question.text)
        columns, rows = run_query(sql)
        answer = write_answer(question.text, sql, columns, rows)
    except CannotAnswer as refusal:
        columns, rows, answer = [], [], str(refusal)
    except Exception as exc:
        error = str(exc)
        raise HTTPException(status_code=502, detail="Impossible de répondre à cette question") from exc
    finally:
        duration = time.perf_counter() - start
        log_question(question.text, sql, error, duration)

    return {"answer": answer, "sql": sql, "columns": columns, "rows": rows}
