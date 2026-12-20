from .llm import complete_json

SYSTEM = (
    "You are a strict but fair technical interviewer scoring a spoken answer "
    "(transcribed, so ignore punctuation/transcription artifacts). Judge technical "
    "substance only; communication is scored separately."
)


def evaluate_answer(question: dict, transcript: str, role: str, level: str) -> dict:
    user = f"""Role: {role} ({level})
Question type: {question['type']}
Question: {question['question']}

Candidate answer:
\"\"\"{transcript or '(no answer)'}\"\"\"

Return JSON:
{{
  "score": number 0-10 overall technical score,
  "correctness": number 0-10,
  "depth": number 0-10,
  "structure": number 0-10 (for behavioral: STAR structure),
  "strengths": [str, ...max 3],
  "gaps": [str, ...max 3 missing or incorrect points],
  "ideal_answer": str (concise model answer, 3-5 sentences),
  "follow_up": str (a likely follow-up question)
}}"""
    return complete_json(SYSTEM, user, max_tokens=1200)
