
from datetime import time
from typing import Literal
from pydantic import BaseModel, Field, model_validator


Day = Literal["M", "T", "W", "TH", "F"]


class Meeting(BaseModel):
    days: list[Day] = Field(min_length=1)
    start_time: time
    end_time: time
    location: str | None = None

    @model_validator(mode="after")
    def validate_times(self):
        if self.start_time >= self.end_time:
            raise ValueError(
                "Start time must be before end time"
            )

        if len(self.days) != len(set(self.days)):
            raise ValueError("Duplicate meeting days")

        return self


class Section(BaseModel):
    section_id: str
    instructor: str | None = None

    status: Literal[
        "open", "closed", "waitlisted", "unknown"
    ] = "unknown"

    meetings: list[Meeting] = Field(min_length=1)


class Course(BaseModel):
    course_id: str
    department: str
    title: str
    description: str

    credit_hours: int = Field(gt=0)

    semester: str

    prerequisites: list[list[str]] | None = None

    sections: list[Section] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_sections(self):
        ids = [section.section_id for section in self.sections]

        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate section IDs")

        return self
