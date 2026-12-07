"""LLM-only baseline for the evaluation: same model, same parse step and same base
prompt, but the whole catalog is given as text and the model answers with free JSON.
No restricted tool, no verifier, no retries. Its output is never marked verified;
eval/run_eval.py judges it afterwards."""
import json

from planner.agent import system_prompt
from planner.models import Attempt, Catalog, PlanResult, StudentPreferences
from planner.parse import ParseError, parse_request

ANSWER_SCHEMA = {"type": "object",
                 "properties": {"section_ids": {"type": "array", "items": {"type": "string"}}},
                 "required": ["section_ids"]}


def plan_baseline(request: str, *, llm, catalog: Catalog,
                  prefs_override: StudentPreferences | None = None,
                  temperature: float = 0.0, seed: int | None = None) -> PlanResult:
    try:
        prefs = prefs_override or parse_request(request, catalog, llm)
    except ParseError as e:
        return PlanResult(status="error", schedule=None, preferences=None, attempts=[], message=str(e))

    catalog = catalog.for_student(prefs.completed_courses)
    messages = [{"role": "system", "content": system_prompt(
                    prefs, list(catalog.courses.values()),
                    'Answer with JSON: {"section_ids": [your chosen section IDs]}.')},
                {"role": "user", "content": request}]
    reply = llm.chat(messages, json_schema=ANSWER_SCHEMA, temperature=temperature, seed=seed)
    try:
        ids = json.loads(reply.content)["section_ids"]
        if not isinstance(ids, list) or not all(isinstance(i, str) for i in ids):
            raise ValueError("section_ids is not a list of strings")
        attempt = Attempt(n=1, section_ids=ids, raw_llm_output=reply.content)
    except (ValueError, KeyError, TypeError) as e:
        attempt = Attempt(n=1, section_ids=[], raw_llm_output=reply.content, error=f"Unreadable answer: {e}")
    return PlanResult(status="no_schedule", schedule=None, preferences=prefs, attempts=[attempt],
                      message="LLM-only baseline: not verified.")
