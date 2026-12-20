"""Speech-to-text with faster-whisper (CTranslate2 build of OpenAI Whisper)."""
from ..config import settings

_model = None


def _get_model():
    global _model
    if _model is None:
        from faster_whisper import WhisperModel

        _model = WhisperModel(
            settings.whisper_model,
            device=settings.whisper_device,
            compute_type=settings.whisper_compute_type,
        )
    return _model


def transcribe(path: str) -> dict:
    segments, info = _get_model().transcribe(path, vad_filter=True, language="en")
    segs = [
        {"start": s.start, "end": s.end, "text": s.text.strip()}
        for s in segments
    ]
    return {
        "text": " ".join(s["text"] for s in segs).strip(),
        "segments": segs,
        "duration": info.duration,
    }
