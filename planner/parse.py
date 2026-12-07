"""Step 1: turn the student's free-text request into checked StudentPreferences."""
import logging

from pydantic import ValidationError

from planner.models import Catalog, StudentPreferences

log = logging.getLogger(__name__)

PROMPT = """You extract a student's course-planning information from their request.

Course catalog (ID: name):
{catalog}

Return JSON with:
- completed_courses: catalog IDs of courses the student says they have completed (map names to IDs)
- min_credits, max_credits: the credit-hour range they want (omit both if not stated)
- avoid_days: days they want to avoid, using codes M, T, W, Th, F
- interests: short topics they are interested in (may be empty)
Return only JSON."""


class ParseError(Exception):
    """The LLM did not produce usable preferences."""


def parse_request(text: str, catalog: Catalog, llm, attempts: int = 2) -> StudentPreferences:
    # All known course IDs, including ones not offered this semester, so "I took Calc I" can map.
    listing = "\n".join(f"{cid}: {catalog.title_of(cid)}" for cid in sorted(catalog.known_ids()))
    messages = [{"role": "system", "content": PROMPT.format(catalog=listing)},
                {"role": "user", "content": text}]
    schema = StudentPreferences.model_json_schema()
    last_error = ""
    for _ in range(attempts):
        reply = llm.chat(messages, json_schema=schema)
        try:
            prefs = StudentPreferences.model_validate_json(reply.content)
        except ValidationError as e:   # bad JSON, wrong types, or min > max
            last_error = str(e)
            continue
        known = catalog.known_ids()
        unknown = [c for c in prefs.completed_courses if c not in known]
        if unknown:
            log.warning("Dropping completed courses not in catalog: %s", unknown)
            prefs.completed_courses = [c for c in prefs.completed_courses if c in known]
        return prefs
    raise ParseError(f"Could not parse the request: {last_error}")
