from fastapi import FastAPI
from pydantic import BaseModel, Field
import os

from dotenv import load_dotenv

load_dotenv()
APP_NAME = os.getenv("APP_NAME", "API")

class Question(BaseModel):
    text: str = Field(title="Question text", min_length=5, max_length=500)


app = FastAPI()


@app.get("/")
async def home():
    return {"message": f"{APP_NAME} fonctionne"}


@app.get("/sante")
async def health_check():
    return {"status": "OK"}


@app.post("/ask")
async def ask_question(question: Question):
    return {"response": f"tu as demandé : {question.text}"}

