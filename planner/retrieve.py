"""Step 2 (the RAG part): find the catalog courses most relevant to the request.

Each course is embedded once as "ID name: description". The request plus the
student's interests is embedded as the query, and courses are ranked by cosine
similarity. Completed courses are removed. Prerequisites are NOT filtered here on
purpose: checking them is the verifier's job.
"""
import numpy as np

from planner import config
from planner.models import Catalog, Course, StudentPreferences

# (embedding model, course texts) -> matrix of course vectors. Keyed by content, so a
# changed catalog or model never reuses stale vectors.
_cache: dict[tuple, np.ndarray] = {}


def course_text(c: Course) -> str:
    return f"{c.id} {c.name}: {c.description}"


def _unit(m: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(m, axis=-1, keepdims=True)
    return m / np.where(norms == 0, 1, norms)


def retrieve(request_text: str, prefs: StudentPreferences, catalog: Catalog, llm,
             k: int = config.TOP_K) -> list[Course]:
    courses = [c for c in catalog.courses.values() if c.id not in set(prefs.completed_courses)]
    if not courses:
        return []
    texts = tuple(course_text(c) for c in courses)
    key = (llm.embed_model, texts)
    if key not in _cache:
        _cache[key] = _unit(np.array(llm.embed(list(texts)), dtype=float))
    query = " ".join(prefs.interests) + " " + request_text
    q = _unit(np.array(llm.embed([query])[0], dtype=float))
    scores = _cache[key] @ q
    order = np.argsort(-scores, kind="stable")
    return [courses[i] for i in order[:k]]
