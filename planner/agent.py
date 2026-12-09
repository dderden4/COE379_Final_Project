"""The planner: a bounded loop of LLM selection, verification and revision.

    parse request -> retrieve courses -> [select via tool call -> verify -> feedback] x MAX_ATTEMPTS

Python controls every step; the LLM is called only to parse the request and to
choose section IDs. A schedule is marked "verified" only when the verifier says so.
"""
import json

from pydantic import BaseModel, ValidationError

from planner import config
from planner.models import (Attempt, Catalog, Course, PlanResult, StudentPreferences,
                            VerificationResult, Violation)
from planner.parse import ParseError, parse_request
from planner.retrieve import retrieve
from planner.verifier import Verifier, VerifierError

INPUT_CHECK = "planner input check"   # name used for problems caught before the verifier runs

SELECT_PROMPT = """You are a course-planning assistant. Choose a schedule of class sections for one semester.

Student:
- Completed courses: {completed}
- Credit hours: between {min_credits} and {max_credits} (inclusive)
- Prefers to avoid days: {avoid}
- Interests: {interests}

Rules: take at most one section per course; every prerequisite must already be completed;
total credits must be within the range; no two sections may meet at overlapping times.

Available courses and sections (choose ONLY from these section IDs):
{listing}

{instruction}"""


class SubmitArgs(BaseModel):
    section_ids: list[str]
    rationale: str = ""


def SUBMIT_TOOL(allowed_ids: list[str]) -> dict:
    return {"type": "function", "function": {
        "name": "submit_schedule",
        "description": "Submit the chosen schedule as a list of section IDs.",
        "parameters": {
            "type": "object",
            "properties": {
                "section_ids": {"type": "array", "items": {"type": "string", "enum": allowed_ids}},
                "rationale": {"type": "string", "description": "One sentence on why."},
            },
            "required": ["section_ids", "rationale"],
        },
    }}


def _listing(courses: list[Course]) -> str:
    lines = []
    for c in courses:
        pre = ", ".join(c.prereqs) or "none"
        lines.append(f"{c.id} {c.name} ({c.credits} credits, prereqs: {pre})")
        for s in c.sections:
            times = "; ".join(f"{m.days} {m.start}-{m.end}" for m in s.meetings)
            lines.append(f"  - section {s.id}: {times}")
    return "\n".join(lines)


def _rejected(kind: str, message: str, courses: list[str] | None = None) -> VerificationResult:
    return VerificationResult(valid=False, verifier_name=INPUT_CHECK,
                              violations=[Violation(kind=kind, courses=courses or [], message=message)])


def system_prompt(prefs: StudentPreferences, courses: list[Course], instruction: str) -> str:
    return SELECT_PROMPT.format(
        completed=", ".join(prefs.completed_courses) or "none",
        min_credits=prefs.min_credits, max_credits=prefs.max_credits,
        avoid=", ".join(prefs.avoid_days) or "none",
        interests=", ".join(prefs.interests) or "none",
        listing=_listing(courses), instruction=instruction)


def plan(request: str, *, llm, verifier: Verifier, catalog: Catalog,
         max_attempts: int = config.MAX_ATTEMPTS, prefs_override: StudentPreferences | None = None,
         temperature: float = 0.0, seed: int | None = None) -> PlanResult:
    # 1. Parse
    try:
        prefs = prefs_override or parse_request(request, catalog, llm)
    except ParseError as e:
        return PlanResult(status="error", schedule=None, preferences=None, attempts=[], message=str(e))

    # Resolve "or" prerequisites for this student, so both verifiers check one fixed route.
    catalog = catalog.for_student(prefs.completed_courses)

    # 2. Retrieve
    courses = retrieve(request, prefs, catalog, llm)
    allowed = [s.id for c in courses for s in c.sections]
    messages = [
        {"role": "system", "content": system_prompt(
            prefs, courses, "Call submit_schedule with your chosen section_ids.")},
        {"role": "user", "content": request},
    ]

    attempts: list[Attempt] = []
    for n in range(1, max_attempts + 1):
        # 3. Select: one tool call
        reply = llm.chat(messages, tools=[SUBMIT_TOOL(allowed)], temperature=temperature, seed=seed)
        raw = reply.tool_call.arguments if reply.tool_call else reply.content
        section_ids: list[str] = []
        if reply.tool_call is None:
            result = _rejected("malformed", "You must call submit_schedule instead of replying with text.")
        else:
            try:
                args = SubmitArgs.model_validate_json(reply.tool_call.arguments)
            except ValidationError:
                result = _rejected("malformed", "submit_schedule arguments must be "
                                   '{"section_ids": [list of section ID strings], "rationale": "..."}.')
            else:
                section_ids = args.section_ids
                outside = [sid for sid in section_ids if sid not in allowed]
                if outside:
                    result = _rejected("unknown_course",
                                       f"{', '.join(outside)} not in the list of available sections.", outside)
                else:
                    # 4. Verify
                    try:
                        result = verifier.verify(section_ids, prefs, catalog)
                    except VerifierError as e:
                        attempts.append(Attempt(n=n, section_ids=section_ids, raw_llm_output=raw, error=str(e)))
                        return PlanResult(status="error", schedule=None, preferences=prefs, attempts=attempts,
                                          message="Verifier failed; no schedule is verified.")

        attempts.append(Attempt(n=n, section_ids=section_ids, raw_llm_output=raw, verification=result))
        if result.valid:
            schedule = [catalog.sections[sid] for sid in section_ids]
            return PlanResult(status="verified", schedule=schedule, preferences=prefs, attempts=attempts,
                              message=f"Verified by {result.verifier_name}.")

        # 5. Revise: send the verifier's exact violations back to the model.
        problems = "\n- ".join(v.message for v in result.violations)
        feedback = (f"Attempt {n} was rejected:\n- {problems}\n"
                    "Submit a corrected schedule using only the allowed section IDs.")
        if reply.tool_call is not None:
            # Standard tool-use format: the model's call, then the result of that call.
            # (Writing the call back as plain text taught the model to answer in text.)
            call_id = reply.tool_call.id or f"call_{n}"
            messages.append({"role": "assistant", "content": "", "tool_calls": [{
                "id": call_id, "type": "function",
                "function": {"name": reply.tool_call.name, "arguments": reply.tool_call.arguments}}]})
            messages.append({"role": "tool", "tool_call_id": call_id, "content": feedback})
        else:
            messages.append({"role": "assistant", "content": reply.content})
            messages.append({"role": "user", "content": feedback})

    return PlanResult(status="no_schedule", schedule=None, preferences=prefs, attempts=attempts,
                      message=f"No valid schedule found after {max_attempts} attempts.")
