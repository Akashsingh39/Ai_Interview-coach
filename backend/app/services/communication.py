"""Communication analysis: local NLP metrics + LLM grammar feedback."""
import re

from .llm import complete_json

FILLERS = [
    "um", "uh", "erm", "like", "you know", "basically", "actually",
    "literally", "sort of", "kind of", "i mean", "so yeah",
]


def _count_fillers(text: str) -> dict[str, int]:
    low = text.lower()
    counts = {}
    for f in FILLERS:
        n = len(re.findall(rf"\b{re.escape(f)}\b", low))
        if n:
            counts[f] = n
    return counts


def speech_metrics(transcript: str, segments: list[dict], duration: float) -> dict:
    words = re.findall(r"[A-Za-z']+", transcript)
    n_words = len(words)
    sentences = [s for s in re.split(r"[.!?]+", transcript) if s.strip()]
    speaking = sum(s["end"] - s["start"] for s in segments) or duration or 1
    wpm = round(n_words / (speaking / 60)) if n_words else 0

    long_pauses = sum(
        1 for a, b in zip(segments, segments[1:]) if b["start"] - a["end"] > 1.5
    )
    fillers = _count_fillers(transcript)
    filler_total = sum(fillers.values())
    filler_rate = round(filler_total / n_words * 100, 1) if n_words else 0
    diversity = round(len({w.lower() for w in words}) / n_words, 2) if n_words else 0
    avg_sentence = round(n_words / len(sentences), 1) if sentences else 0

    score = 10.0
    if wpm and not 110 <= wpm <= 170:
        score -= min(2.5, abs(wpm - 140) / 20)
    score -= min(3, filler_rate * 0.6)
    score -= min(1.5, long_pauses * 0.5)
    if n_words < 40:
        score -= 2
    if avg_sentence > 35:
        score -= 1

    return {
        "word_count": n_words,
        "words_per_minute": wpm,
        "filler_words": fillers,
        "filler_rate_per_100_words": filler_rate,
        "long_pauses": long_pauses,
        "vocabulary_diversity": diversity,
        "avg_sentence_length": avg_sentence,
        "delivery_score": round(max(0, score), 1),
    }


def grammar_feedback(transcript: str) -> dict:
    if len(transcript.split()) < 5:
        return {"grammar_score": 0, "issues": [], "clarity_tips": ["Answer was too short to assess."]}
    system = (
        "You are a spoken-English and interview-communication coach. The text is a "
        "speech transcript, so do not flag punctuation or capitalization."
    )
    user = f"""Transcript:
\"\"\"{transcript}\"\"\"

Return JSON:
{{
  "grammar_score": number 0-10,
  "issues": [{{"original": str, "correction": str, "note": str}}] (max 5),
  "clarity_tips": [str] (max 3, specific to this answer),
  "improved_opening": str (a stronger first sentence for this answer)
}}"""
    return complete_json(system, user, max_tokens=900)
