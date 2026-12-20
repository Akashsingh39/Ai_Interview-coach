from .llm import complete_json


def build_report(session: dict) -> dict:
    results = [r for r in session["results"].values()]
    if not results:
        return {"summary": "No answers yet.", "scores": {}, "plan": []}

    avg = lambda xs: round(sum(xs) / len(xs), 1) if xs else 0
    technical = avg([r["evaluation"].get("score", 0) for r in results])
    delivery = avg([r["metrics"]["delivery_score"] for r in results])
    grammar = avg([r["grammar"].get("grammar_score", 0) for r in results])
    communication = avg([delivery, grammar])
    overall = round(technical * 0.6 + communication * 0.4, 1)

    digest = [
        {
            "question": r["question"]["question"],
            "skill": r["question"]["skill"],
            "technical_score": r["evaluation"].get("score"),
            "gaps": r["evaluation"].get("gaps", []),
            "wpm": r["metrics"]["words_per_minute"],
            "filler_rate": r["metrics"]["filler_rate_per_100_words"],
            "grammar_issues": [i.get("note") for i in r["grammar"].get("issues", [])],
        }
        for r in results
    ]
    system = "You are an interview coach creating a personalised improvement plan."
    user = f"""Role: {session['role']} ({session['level']})
Resume skills: {', '.join(session['skills'])}
Scores: technical {technical}/10, delivery {delivery}/10, grammar {grammar}/10
Per-question data: {digest}

Return JSON:
{{
  "summary": str (3 sentences, honest and encouraging),
  "top_strengths": [str, max 3],
  "priority_areas": [{{"area": str, "why": str}}] (max 4),
  "plan": [{{"day": int 1-7, "focus": str, "tasks": [str, ...2-3 concrete tasks], "minutes": int}}],
  "practice_questions": [str, max 5]
}}"""
    coach = complete_json(system, user, max_tokens=1800)
    return {
        "scores": {
            "overall": overall,
            "technical": technical,
            "communication": communication,
            "delivery": delivery,
            "grammar": grammar,
        },
        **coach,
    }
