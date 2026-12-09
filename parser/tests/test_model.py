
import pytest

from pydantic import ValidationError
from models import Course, Section, Meeting


def test_valid_meeting():
    meeting = Meeting(
        days=["M", "W", "F"],
        start_time="09:00",
        end_time="09:50",
        location="EER 1.518"
    )

    assert meeting.start_time.hour == 9
    assert len(meeting.days) == 3


def test_invalid_meeting_time():
    with pytest.raises(ValidationError):
        Meeting(
            days=["M", "W", "F"],
            start_time="11:00",
            end_time="10:00"
        )


def test_invalid_day():
    with pytest.raises(ValidationError):
        Meeting(
            days=["Monday"],
            start_time="09:00",
            end_time="09:50"
        )


def test_duplicate_days():
    with pytest.raises(ValidationError):
        Meeting(
            days=["M", "M"],
            start_time="09:00",
            end_time="09:50"
        )


def test_valid_course():
    course = Course(
        course_id="ECE319K",
        department="ECE",
        title="Introduction to Embedded Systems",
        description="Embedded processors and programming.",
        credit_hours=3,
        semester="Fall 2026",
        prerequisites=[["ECE312"]],
        sections=[
            Section(
                section_id="12345",
                instructor="Sample Instructor",
                status="open",
                meetings=[
                    Meeting(
                        days=["M", "W", "F"],
                        start_time="09:00",
                        end_time="09:50"
                    )
                ]
            )
        ]
    )

    assert course.credit_hours == 3
    assert course.course_id == "ECE319K"
    assert len(course.sections) == 1


def test_invalid_credit_hours():
    with pytest.raises(ValidationError):
        Course(
            course_id="ECE319K",
            department="ECE",
            title="Embedded Systems",
            description="Sample course.",
            credit_hours=-3,
            semester="Fall 2026",
            prerequisites=[],
            sections=[
                Section(
                    section_id="12345",
                    meetings=[
                        Meeting(
                            days=["T", "TH"],
                            start_time="09:00",
                            end_time="10:30"
                        )
                    ]
                )
            ]
        )
