"""Loads the trusted course catalog. This is the only code that reads catalog files,
so a converter for Nick's scraped format goes here and nothing else has to change."""
import json
from pathlib import Path

from planner.models import Catalog, Course

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "data" / "synthetic_catalog.json"


def load_catalog(path: str | Path = DEFAULT_PATH) -> Catalog:
    raw = json.loads(Path(path).read_text())
    courses = [Course.model_validate(c) for c in raw["courses"]]
    return Catalog(courses={c.id: c for c in courses})
