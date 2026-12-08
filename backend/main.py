import io
from pathlib import Path
from typing import Dict

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

load_dotenv(Path(__file__).parent / ".env")

import analysis
import embeddings
import quiz

app = FastAPI(title="MoSPI Learning Platform API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_UPLOAD = 5 * 1024 * 1024


class AssessRequest(BaseModel):
    role: str
    scores: Dict[str, float]


@app.get("/api/health")
def health():
    return {"status": "ok", "embeddings": embeddings.backend_name()}


@app.get("/api/catalog")
def catalog():
    return analysis.COMPETENCIES


@app.post("/api/assess")
def assess(req: AssessRequest):
    try:
        gaps = analysis.find_gaps(req.role, req.scores)
    except KeyError:
        raise HTTPException(status_code=404, detail="Unknown role")
    recommendations = analysis.recommend_courses(gaps)
    return {
        "gaps": gaps,
        "recommendations": recommendations,
        "plan": analysis.learning_plan(recommendations),
        "embeddings": embeddings.backend_name(),
    }


def extract_text(name, data):
    lower = name.lower()
    if lower.endswith(".pdf"):
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(data))
        return " ".join((page.extract_text() or "") for page in reader.pages)
    return data.decode("utf-8", errors="ignore")


@app.post("/api/quiz")
async def create_quiz(
    file: UploadFile = File(None),
    text: str = Form(""),
    count: int = Form(5),
):
    count = max(1, min(count, 15))
    material = text
    if file is not None:
        data = await file.read()
        if len(data) > MAX_UPLOAD:
            raise HTTPException(status_code=413, detail="File is larger than 5 MB")
        material = extract_text(file.filename or "", data)
    if len(material.split()) < 30:
        raise HTTPException(status_code=400, detail="Provide at least 30 words of study material")
    result = quiz.make_quiz(material, count)
    if not result["questions"]:
        raise HTTPException(status_code=422, detail="Could not build questions from this material")
    return result
