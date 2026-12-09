"""The verifier interface, plus a Python reference checker that stands in for
Victoria's Lean verifier until her interface is ready.

Anything that implements `Verifier` can be plugged into the planner. A verifier
that cannot give an answer (crash, timeout, unreadable output) must raise
VerifierError so the planner never treats the schedule as verified.
"""
import json
import os
import re
import subprocess
from itertools import combinations
from typing import Protocol

from planner import config
from planner.models import Catalog, StudentPreferences, VerificationResult, Violation


WEEK = ["M", "T", "W", "Th", "F", "S", "Su"]


class VerifierError(Exception):
    """The verifier failed to produce a result. Never treat this as 'valid'."""


class Verifier(Protocol):
    name: str

    def verify(self, section_ids: list[str], prefs: StudentPreferences,
               catalog: Catalog) -> VerificationResult: ...


class PythonVerifier:
    """Checks the five mandatory rules from docs/requirements.md and reports every violation."""

    name = "Python reference checker"

    def verify(self, section_ids, prefs, catalog):
        violations: list[Violation] = []
        sections = catalog.sections

        # 1. Every section must exist in the trusted catalog.
        known = [sid for sid in section_ids if sid in sections]
        for sid in section_ids:
            if sid not in sections:
                violations.append(Violation(kind="unknown_course", courses=[sid],
                                            message=f"{sid} does not exist in the course catalog"))

        # 2. At most one section per course.
        seen: dict[str, str] = {}
        for sid in known:
            cid = sections[sid].course_id
            if cid in seen:
                violations.append(Violation(kind="duplicate_course", courses=[seen[cid], sid],
                                            message=f"{seen[cid]} and {sid} are both sections of {cid}"))
            else:
                seen[cid] = sid

        # 3. Every prerequisite must already be completed.
        done = set(prefs.completed_courses)
        for cid in seen:
            for pre in catalog.courses[cid].prereqs:
                if pre not in done:
                    violations.append(Violation(kind="prereq", courses=[cid],
                                                message=f"{cid} requires {pre}, which is not completed"))

        # 4. Total credits within [min, max] (inclusive), counted once per course.
        total = sum(catalog.courses[cid].credits for cid in seen)
        if total < prefs.min_credits:
            violations.append(Violation(kind="min_credits",
                                        message=f"Total {total} credits is below minimum {prefs.min_credits}"))
        if total > prefs.max_credits:
            violations.append(Violation(kind="max_credits",
                                        message=f"Total {total} credits exceeds maximum {prefs.max_credits}"))

        # 5. No two meetings overlap on a shared day. Back-to-back (end == start) is fine.
        for a, b in combinations(seen.values(), 2):
            for ma in sections[a].meetings:
                for mb in sections[b].meetings:
                    shared = ma.day_set() & mb.day_set()
                    (a0, a1), (b0, b1) = ma.minutes(), mb.minutes()
                    if shared and a0 < b1 and b0 < a1:
                        start, end = max(a0, b0), min(a1, b1)
                        day = "/".join(d for d in WEEK if d in shared)
                        violations.append(Violation(
                            kind="time_conflict", courses=[a, b],
                            message=f"{a} and {b} overlap on {day} "
                                    f"{start // 60:02d}:{start % 60:02d}-{end // 60:02d}:{end % 60:02d}"))

        return VerificationResult(valid=not violations, violations=violations, verifier_name=self.name)


# ---------------------------------------------------------------------------
# Victoria's Lean verifier (formal_methods/ScheduleVerifier.lean)
# ---------------------------------------------------------------------------

DAY_NUMBER = {"M": 1, "T": 2, "W": 3, "Th": 4, "F": 5, "S": 6, "Su": 7}

# Lean's message formats (see getViolations in ScheduleVerifier.lean) -> our violation kinds.
LEAN_MESSAGES = [
    (re.compile(r"^(\S+) is missing prerequisite \S+$"), "prereq"),
    (re.compile(r"^Total credits \(\d+\) below minimum"), "min_credits"),
    (re.compile(r"^Total credits \(\d+\) above maximum"), "max_credits"),
    (re.compile(r"^(\S+) conflicts with (\S+)$"), "time_conflict"),
    (re.compile(r"^Duplicate course: (\S+)$"), "duplicate_course"),
    (re.compile(r"unknown section ID"), "unknown_course"),
    (re.compile(r"^Invalid meeting times for (\S+)$"), "malformed"),
]


class LeanVerifier:
    """Runs the compiled Lean verifier as a subprocess, speaking one line of JSON each way.

    Request:  {"student": {...}, "catalog": [one entry per section], "candidateSchedule": [section ids]}
    Response: {"valid": bool, "violations": [message strings]}

    Anything other than a clean, self-consistent answer raises VerifierError, so a
    crash, timeout or garbled reply can never turn into a "verified" schedule.
    """

    name = "Lean verifier (formally proved checker)"

    def __init__(self, binary: str = config.LEAN_BINARY, timeout: float = config.LEAN_TIMEOUT):
        self.binary = binary
        self.timeout = timeout

    def available(self) -> bool:
        return os.access(self.binary, os.X_OK)

    @staticmethod
    def build_request(section_ids: list[str], prefs: StudentPreferences, catalog: Catalog) -> dict:
        entries = []
        for course in catalog.courses.values():
            for sec in course.sections:
                meetings = []
                for m in sec.meetings:
                    start, end = m.minutes()
                    for day in sorted(m.day_set(), key=DAY_NUMBER.get):
                        meetings.append({"day": DAY_NUMBER[day], "startTime": start, "endTime": end})
                entries.append({"sectionId": sec.id, "courseId": course.id, "creditHours": course.credits,
                                "prerequisites": course.prereqs, "meetings": meetings})
        return {"student": {"completedCourses": prefs.completed_courses,
                            "minCredits": prefs.min_credits, "maxCredits": prefs.max_credits},
                "catalog": entries, "candidateSchedule": section_ids}

    @staticmethod
    def to_violations(messages: list[str]) -> list[Violation]:
        out = []
        for msg in messages:
            for pattern, kind in LEAN_MESSAGES:
                m = pattern.search(msg)
                if m:
                    out.append(Violation(kind=kind, courses=list(m.groups()), message=msg))
                    break
            else:
                out.append(Violation(kind="other", message=msg))   # a rule we don't know yet
        return out

    def verify(self, section_ids, prefs, catalog):
        if not self.available():
            raise VerifierError(f"Lean verifier not found at {self.binary}. Build it with: "
                                "cd formal_methods && MACOSX_DEPLOYMENT_TARGET=14.0 lake build")
        line = json.dumps(self.build_request(section_ids, prefs, catalog)) + "\n"
        try:
            proc = subprocess.run([self.binary], input=line, capture_output=True, text=True,
                                  timeout=self.timeout)
        except subprocess.TimeoutExpired:
            raise VerifierError(f"Lean verifier timed out after {self.timeout}s")
        except OSError as e:
            raise VerifierError(f"Could not run Lean verifier: {e}")
        if proc.returncode != 0:
            raise VerifierError(f"Lean verifier exited with code {proc.returncode}: {proc.stderr.strip()[:300]}")
        try:
            reply = json.loads(proc.stdout)
            valid, messages = reply["valid"], reply["violations"]
            if not isinstance(valid, bool) or not all(isinstance(s, str) for s in messages):
                raise TypeError("wrong field types")
        except (ValueError, KeyError, TypeError) as e:
            raise VerifierError(f"Unreadable reply from Lean verifier: {e}: {proc.stdout[:300]!r}")
        if any(s.startswith("Invalid input") for s in messages):
            raise VerifierError(f"Lean verifier rejected our request format: {messages}")
        if valid and messages:
            raise VerifierError(f"Lean verifier said valid but listed violations: {messages}")
        violations = self.to_violations(messages)
        if not valid and not violations:
            violations = [Violation(kind="other", message="Rejected by the Lean verifier")]
        return VerificationResult(valid=valid, violations=violations, verifier_name=self.name)


def make_verifier(kind: str = config.VERIFIER) -> Verifier:
    """The verifier named in config: "lean" (default) or "python"."""
    return LeanVerifier() if kind == "lean" else PythonVerifier()
