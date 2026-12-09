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
    prereqs: list[str] = []   # all required (AND); this is what the verifiers check
    # Alternative routes from the scraper, e.g. [["A","B"],["C"]] = (A and B) or C.
    # Catalog.for_student() picks one route per student and copies it into `prereqs`.
    prereq_options: list[list[str]] | None = None
    description: str = ""
    sections: list[Section]


class Catalog(BaseModel):
    courses: dict[str, Course]
    titles: dict[str, str] = {}   # names of courses not offered this semester (e.g. prerequisites)

    @property
    def sections(self) -> dict[str, Section]:
        return {s.id: s for c in self.courses.values() for s in c.sections}

    def course_of(self, section_id: str) -> Course:
        return self.courses[self.sections[section_id].course_id]

    def known_ids(self) -> set[str]:
        """Every course ID a student could have completed: offered, titled, or named as a prerequisite."""
        ids = set(self.courses) | set(self.titles)
        for c in self.courses.values():
            ids |= set(c.prereqs)
            for route in c.prereq_options or []:
                ids |= set(route)
        return ids

    def title_of(self, course_id: str) -> str:
        if course_id in self.courses:
            return self.courses[course_id].name
        return self.titles.get(course_id, course_id)

    def for_student(self, completed: list[str]) -> "Catalog":
        """Pick one prerequisite route per course: the first one this student has fully completed,
        otherwise the first one. The verifier may then reject a schedule a different route would
        allow, but it can never accept one the student isn't qualified for."""
        done = set(completed)
        courses = {}
        for cid, c in self.courses.items():
            if c.prereq_options:
                route = next((r for r in c.prereq_options if set(r) <= done), c.prereq_options[0])
                c = c.model_copy(update={"prereqs": list(route)})
            courses[cid] = c
        return Catalog(courses=courses, titles=self.titles)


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
