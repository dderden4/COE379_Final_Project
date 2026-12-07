from typing import Literal
from datetime import time, datetime

from pydantic import BaseModel, Field, model_validator

from .config import SEMESTER


Day = Literal["M", "T", "W", "TH", "F", "S"]

Status = Literal[
    "open",
    "closed",
    "waitlisted",
    "unknown"
]


class Meeting(BaseModel):
    days: list[Day] = Field(min_length=1)
    start_time: time
    end_time: time
    location: str | None = None

    @model_validator(mode="after")
    def validate_meeting(self):
        if self.start_time >= self.end_time:
            raise ValueError("Invalid meeting time range")

        if len(self.days) != len(set(self.days)):
            raise ValueError("Duplicate meeting days")

        return self


class Section(BaseModel):
    section_id: str = Field(pattern=r"^\d{5}$")
    instructor: str | None = None
    status: Status = "unknown"
    meetings: list[Meeting] = Field(min_length=1)


class Course(BaseModel):
    course_id: str = Field(
        pattern=r"^[A-Z]+\d{3}[A-Z]?$"
    )
    department: str
    title: str = Field(min_length=1)
    description: str = Field(min_length=1)
    credit_hours: int = Field(gt=0)

    semester: Literal["Spring 2027"] = SEMESTER

    prerequisites: list[list[str]] | None
    sections: list[Section] = Field(min_length=1)


class Catalog(BaseModel):
    semester: Literal["Spring 2027"] = SEMESTER
    source: str
    scraped_at: datetime
    courses: list[Course]
    course_titles: dict[str, str]

    @model_validator(mode="after")
    def validate_catalog(self):
        course_ids = set()
        section_ids = set()

        for course in self.courses:

            if course.course_id in course_ids:
                raise ValueError(
                    f"Duplicate course: {course.course_id}"
                )

            course_ids.add(course.course_id)

            if course.course_id not in self.course_titles:
                raise ValueError(
                    f"Missing title: {course.course_id}"
                )

            for section in course.sections:

                if section.section_id in section_ids:
                    raise ValueError(
                        f"Duplicate section: {section.section_id}"
                    )

                section_ids.add(section.section_id)

            for alternative in course.prerequisites or []:
                for prerequisite in alternative:

                    if prerequisite not in self.course_titles:
                        raise ValueError(
                            f"Missing prerequisite title: "
                            f"{prerequisite}"
                        )

        return self