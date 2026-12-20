"""Resume parsing (PDF / DOCX / TXT) and NLP-based skill extraction."""
import io

import spacy
from spacy.matcher import PhraseMatcher

SKILLS = [
    "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust", "sql",
    "react", "angular", "vue", "node.js", "express", "django", "flask", "fastapi",
    "spring boot", "html", "css", "tailwind", "redux", "next.js",
    "machine learning", "deep learning", "nlp", "computer vision", "pytorch",
    "tensorflow", "scikit-learn", "pandas", "numpy", "llm", "langchain",
    "docker", "kubernetes", "aws", "azure", "gcp", "terraform", "ci/cd", "git",
    "postgresql", "mysql", "mongodb", "redis", "kafka", "rabbitmq", "graphql",
    "rest api", "microservices", "data structures", "algorithms", "system design",
    "linux", "agile", "scrum", "unit testing", "pytest", "jest",
]

_nlp = spacy.blank("en")
_matcher = PhraseMatcher(_nlp.vocab, attr="LOWER")
_matcher.add("SKILLS", [_nlp.make_doc(s) for s in SKILLS])


def extract_text(filename: str, data: bytes) -> str:
    name = filename.lower()
    if name.endswith(".pdf"):
        from pypdf import PdfReader

        reader = PdfReader(io.BytesIO(data))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if name.endswith(".docx"):
        from docx import Document

        doc = Document(io.BytesIO(data))
        return "\n".join(p.text for p in doc.paragraphs)
    return data.decode("utf-8", errors="ignore")


def extract_skills(text: str) -> list[str]:
    doc = _nlp.make_doc(text)
    found = {doc[s:e].text.lower() for _, s, e in _matcher(doc)}
    return sorted(found)
