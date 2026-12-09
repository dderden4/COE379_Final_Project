"""Loads the trusted course catalog. This is the only code that reads catalog files.

Two formats are accepted:
- the planner's own (data/synthetic_catalog.json): {"courses": [{"id", "name", "credits", ...}]}
- the scraper's, from Nick (docs/catalog_format.md): a list of courses, or
  {"courses": [...], "course_titles": {...}}, with "course_id", "title", "credit_hours", ...
"""
import json
import logging
from pathlib import Path

from planner import config
from planner.models import Catalog, Course

log = logging.getLogger(__name__)

DEFAULT_PATH = Path(config.CATALOG)

# Scraper day codes -> our day codes (ours use "Th" for Thursday).
DAY = {"M": "M", "T": "T", "W": "W", "TH": "Th", "F": "F", "S": "S", "SU": "Su"}


def _from_scraper(c: dict) -> Course | None:
    """Convert one course in Nick's format. Returns None if it can't be used safely."""
    if c.get("prerequisites") is None:
        log.warning("Skipping %s: prerequisites could not be parsed", c.get("course_id"))
        return None
    routes = [list(r) for r in c["prerequisites"]]
    sections = []
    for s in c["sections"]:
        meetings = [{"days": "".join(DAY[d.upper()] for d in m["days"]),
                     "start": m["start_time"][:5], "end": m["end_time"][:5]} for m in s["meetings"]]
        sections.append({"id": s["section_id"], "course_id": c["course_id"], "meetings": meetings,
                         "instructor": s.get("instructor") or ""})
    return Course(id=c["course_id"], name=c["title"], credits=c["credit_hours"],
                  description=c.get("description") or c["title"],
                  prereqs=routes[0] if routes else [],
                  prereq_options=routes if len(routes) > 1 else None,
                  sections=sections)


def load_catalog(path: str | Path = DEFAULT_PATH) -> Catalog:
    raw = json.loads(Path(path).read_text())
    items = raw if isinstance(raw, list) else raw["courses"]
    titles = {} if isinstance(raw, list) else raw.get("course_titles", {})
    if items and "course_id" in items[0]:          # Nick's scraper format
        courses = [c for c in map(_from_scraper, items) if c is not None]
    else:                                           # our own format
        courses = [Course.model_validate(c) for c in items]
    return Catalog(courses={c.id: c for c in courses}, titles=titles)
