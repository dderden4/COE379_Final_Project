"""Data shapes shared by every part of the planner (Pydantic models)."""
import re
from typing import Literal

from pydantic import BaseModel, model_validator

from planner import config


class Meeting(BaseModel):
    days: str   # e.g. "MWF" or "TTh"
    start: str  # "HH:MM", 24-hour
    end: str

    def day_set(self) -> set[str]:
        return set(re.findall(r"Th|Su|M|T|W|F|S", self.days))

    def minutes(self) -> tuple[int, int]:
        def to_min(t: str) -> int:
            h, m = t.split(":")
            return int(h) * 60 + int(m)
        return to_min(self.start), to_min(self.end)


class Section(BaseModel):
    id: str          # e.g. "C102-01" (for real UT data: the unique number)
    course_id: str
    meetings: list[Meeting]
    instructor: str = ""


class Course(BaseModel):
    id: str
    name: str
    credits: int
    prereqs: list[str] = []   # all required (AND); stored per course, not per section
    description: str = ""
    sections: list[Section]


class Catalog(BaseModel):
    courses: dict[str, Course]

    @property
    def sections(self) -> dict[str, Section]:
        return {s.id: s for c in self.courses.values() for s in c.sections}

    def course_of(self, section_id: str) -> Course:
        return self.courses[self.sections[section_id].course_id]


class StudentPreferences(BaseModel):
    completed_courses: list[str] = []
    min_credits: int = config.DEFAULT_MIN_CREDITS
    max_credits: int = config.DEFAULT_MAX_CREDITS
    avoid_days: list[str] = []   # soft preference, codes M/T/W/Th/F
    interests: list[str] = []    # soft preference, used for retrieval

    @model_validator(mode="after")
    def _min_le_max(self):
        if self.min_credits > self.max_credits:
            raise ValueError("min_credits must be <= max_credits")
        return self


ViolationKind = Literal["unknown_course", "prereq", "min_credits", "max_credits",
                        "time_conflict", "duplicate_course", "malformed", "other"]


class Violation(BaseModel):
    kind: ViolationKind
    courses: list[str] = []
    message: str


class VerificationResult(BaseModel):
    valid: bool
    violations: list[Violation]
    verifier_name: str


class Attempt(BaseModel):
    n: int
    section_ids: list[str]
    raw_llm_output: str
    verification: VerificationResult | None = None
    error: str | None = None


class PlanResult(BaseModel):
    status: Literal["verified", "no_schedule", "error"]
    schedule: list[Section] | None
    preferences: StudentPreferences | None
    attempts: list[Attempt]
    message: str = ""
