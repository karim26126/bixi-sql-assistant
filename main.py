import os

from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field
from generate_sql import generate_sql
from run_query import run_query
from write_answer import write_answer

from dotenv import load_dotenv

load_dotenv()
APP_NAME = os.getenv("APP_NAME", "API")

class Question(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    text: str = Field(title="Question text", min_length=5, max_length=500)


app = FastAPI()


@app.get("/health")
async def health_check():
    return {"status": "OK"}


@app.post("/ask")
def ask_question(question: Question):
    sql = generate_sql(question.text)
    columns, rows = run_query(sql)
    answer = write_answer(question.text, columns, rows)
    return {"answer": answer, "sql": sql, "columns": columns, "rows": rows}

