import os
import tempfile
import uuid

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .config import settings
from .services import communication, evaluator, planner, questions, resume, transcription

app = FastAPI(title="AI Interview Coach", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",")],
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory store. Swap for Postgres/Redis to persist sessions across restarts.
SESSIONS: dict[str, dict] = {}


def _get(session_id: str) -> dict:
    session = SESSIONS.get(session_id)
    if not session:
        raise HTTPException(404, "Session not found")
    return session


def _score_answer(session: dict, index: int, transcript: str, segments: list, duration: float):
    if not 0 <= index < len(session["questions"]):
        raise HTTPException(400, "Invalid question index")
    q = session["questions"][index]
    metrics = communication.speech_metrics(transcript, segments, duration)
    result = {
        "question": q,
        "transcript": transcript,
        "metrics": metrics,
        "evaluation": evaluator.evaluate_answer(q, transcript, session["role"], session["level"]),
        "grammar": communication.grammar_feedback(transcript),
    }
    session["results"][index] = result
    return result


@app.get("/api/health")
def health():
    return {"status": "ok", "llm": settings.llm_provider, "whisper": settings.whisper_model}


@app.post("/api/sessions")
async def create_session(
    resume_file: UploadFile = File(...),
    role: str = Form("Software Engineer"),
    level: str = Form("junior"),
    num_questions: int = Form(6),
):
    data = await resume_file.read()
    text = resume.extract_text(resume_file.filename or "resume.txt", data).strip()
    if len(text) < 100:
        raise HTTPException(422, "Could not read enough text from the resume.")
    skills = resume.extract_skills(text)
    qs = questions.generate_questions(text, skills, role, level, max(3, min(num_questions, 12)))

    session_id = uuid.uuid4().hex
    SESSIONS[session_id] = {
        "role": role, "level": level, "skills": skills,
        "questions": qs, "results": {},
    }
    return {"session_id": session_id, "skills": skills, "questions": qs}


@app.post("/api/sessions/{session_id}/answer/audio")
async def answer_audio(session_id: str, index: int = Form(...), audio: UploadFile = File(...)):
    session = _get(session_id)
    suffix = os.path.splitext(audio.filename or "")[1] or ".webm"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await audio.read())
        path = tmp.name
    try:
        tr = transcription.transcribe(path)
    finally:
        os.unlink(path)
    return _score_answer(session, index, tr["text"], tr["segments"], tr["duration"])


class TextAnswer(BaseModel):
    index: int
    text: str


@app.post("/api/sessions/{session_id}/answer/text")
def answer_text(session_id: str, body: TextAnswer):
    """Fallback for users without a microphone. Delivery metrics are estimated."""
    session = _get(session_id)
    words = len(body.text.split())
    est_duration = max(words / 2.3, 1)  # ~140 wpm
    segs = [{"start": 0.0, "end": est_duration, "text": body.text}]
    return _score_answer(session, body.index, body.text, segs, est_duration)


@app.get("/api/sessions/{session_id}/report")
def report(session_id: str):
    return planner.build_report(_get(session_id))
