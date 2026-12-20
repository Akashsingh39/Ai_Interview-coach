# AI Interview Coach

Practice interviews with questions generated from **your own resume**, answer out loud, and get scored on technical accuracy, grammar and delivery. At the end you get a personalised 7-day improvement plan.

## Features

| Feature | How it works |
| --- | --- |
| Resume-based questions | PDF/DOCX/TXT parsing, spaCy `PhraseMatcher` skill extraction, then an LLM writes project, technical and behavioral questions grounded in the resume |
| Voice mock interview | Browser `MediaRecorder` captures audio, the backend transcribes it with Whisper (`faster-whisper`), and questions can be read aloud with the Web Speech API |
| Technical answer evaluation | LLM scores correctness, depth and structure (STAR for behavioral), lists gaps, and gives a model answer and likely follow-up |
| Grammar and communication feedback | Local NLP metrics (words per minute, filler words, long pauses, vocabulary diversity, sentence length) plus LLM grammar corrections and a stronger opening line |
| Personalised improvement plan | Aggregates all answers into overall, technical, delivery and grammar scores, priority areas, a 7-day plan and extra practice questions |
| Typing fallback | No microphone? Type the answer instead |

## Architecture

```
React (Vite)  ──/api──▶  FastAPI
                          ├─ services/resume.py         pypdf, python-docx, spaCy
                          ├─ services/questions.py      LLM
                          ├─ services/transcription.py  Whisper
                          ├─ services/evaluator.py      LLM
                          ├─ services/communication.py  NLP metrics + LLM
                          └─ services/planner.py        scores + LLM plan
```

## Setup

Requirements: Python 3.10+, Node 18+, `ffmpeg` on PATH, and an Anthropic or OpenAI API key.

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                  # add your API key
uvicorn app.main:app --reload --port 8000
```

The first voice answer downloads the Whisper model. Use `WHISPER_MODEL=tiny` for fast CPU testing, `small` or larger for better accuracy.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. Allow microphone access when asked.

## API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/health` | Check config |
| POST | `/api/sessions` | Upload resume (`resume_file`, `role`, `level`, `num_questions`), returns session, skills and questions |
| POST | `/api/sessions/{id}/answer/audio` | Voice answer (`index`, `audio`), returns transcript and feedback |
| POST | `/api/sessions/{id}/answer/text` | Typed answer (`index`, `text`) |
| GET | `/api/sessions/{id}/report` | Final scores and improvement plan |

Interactive docs at http://localhost:8000/docs.

## Notes and limitations

- Sessions are stored in memory, so they reset when the server restarts. Replace `SESSIONS` in `main.py` with a database for persistence.
- Resumes are sent to the configured LLM provider. Do not use real sensitive data unless you accept that.
- Scores come from an LLM and are guidance, not a hiring verdict.

## Roadmap

- User accounts and progress tracking across sessions
- Pronunciation and tone analysis
- Follow-up questions generated live from each answer
- Docker Compose deployment
- Export report as PDF

## License

MIT
