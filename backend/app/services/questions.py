from .llm import complete_json

SYSTEM = (
    "You are a senior interviewer. Generate interview questions grounded in the "
    "candidate's actual resume. Mix project deep-dives, core technical concepts, "
    "and 1-2 behavioral questions. Questions must be answerable aloud in 1-2 minutes."
)


def generate_questions(resume_text: str, skills: list[str], role: str, level: str, n: int):
    user = f"""Target role: {role}
Seniority: {level}
Detected skills: {', '.join(skills) or 'none detected'}
Number of questions: {n}

Resume:
{resume_text[:8000]}

Return a JSON array of {n} objects:
{{"question": str, "type": "project" | "technical" | "behavioral", "skill": str}}"""
    items = complete_json(SYSTEM, user, max_tokens=1500)
    return [
        {"question": q["question"], "type": q.get("type", "technical"), "skill": q.get("skill", "")}
        for q in items[:n]
    ]
