
from datetime import time
from itertools import combinations

from pydantic import BaseModel, Field, model_validator

from course_planner.models import Course, Section, Meeting, Day
from course_planner.catalog import CourseCatalog, SAMPLE_PATH
from course_planner.eligibility import filter_eligible


class SchedulePreferences(BaseModel):
    """Hard scheduling constraints for a student."""

    min_credits: int = Field(default=12, ge=0)
    max_credits: int = Field(default=16, ge=0)

    earliest_start: time | None = None
    latest_end: time | None = None

    allowed_days: list[Day] | None = None

    blocked_times: list[Meeting] = Field(
        default_factory=list
    )

    @model_validator(mode="after")
    def validate_preferences(self):

        if self.min_credits > self.max_credits:
            raise ValueError(
                "Minimum credits cannot exceed maximum credits"
            )

        if (
            self.earliest_start is not None
            and self.latest_end is not None
            and self.earliest_start >= self.latest_end
        ):
            raise ValueError(
                "Earliest start must precede latest end"
            )

        return self


class ScheduledCourse(BaseModel):
    """A course paired with one selected section."""

    course: Course
    section: Section

    @model_validator(mode="after")
    def validate_section(self):

        if self.section not in self.course.sections:

            raise ValueError(
                "Selected section does not belong to course"
            )

        return self


def meetings_conflict(
    meeting_a: Meeting,
    meeting_b: Meeting
) -> bool:
    """Determine whether two meetings overlap."""

    shared_days = (
        set(meeting_a.days)
        & set(meeting_b.days)
    )

    if not shared_days:
        return False

    return (
        meeting_a.start_time < meeting_b.end_time
        and
        meeting_b.start_time < meeting_a.end_time
    )


def sections_conflict(
    section_a: Section,
    section_b: Section
) -> bool:
    """Check every meeting pair between two sections."""

    return any(
        meetings_conflict(meeting_a, meeting_b)

        for meeting_a in section_a.meetings
        for meeting_b in section_b.meetings
    )


def section_has_internal_conflicts(
    section: Section
) -> bool:
    """Detect overlapping meetings within one section."""

    return any(
        meetings_conflict(meeting_a, meeting_b)

        for meeting_a, meeting_b
        in combinations(section.meetings, 2)
    )


def has_schedule_conflicts(
    schedule: list[ScheduledCourse]
) -> bool:
    """Check an entire schedule for meeting conflicts."""

    # Check meetings within individual sections
    for item in schedule:

        if section_has_internal_conflicts(item.section):
            return True

    # Check conflicts between sections
    return any(
        sections_conflict(item_a.section, item_b.section)

        for item_a, item_b
        in combinations(schedule, 2)
    )


def can_add_section(
    section: Section,
    schedule: list[ScheduledCourse]
) -> bool:
    """Determine whether a section fits an existing schedule."""

    if section_has_internal_conflicts(section):
        return False

    return not any(
        sections_conflict(section, item.section)
        for item in schedule
    )



def matches_blocked_times(
    section: Section,
    blocked_times: list[Meeting]
) -> bool:
    """Return True if a section avoids all blocked times."""

    return not any(
        meetings_conflict(meeting, blocked)

        for meeting in section.meetings
        for blocked in blocked_times
    )


def matches_allowed_days(
    section: Section,
    allowed_days: list[Day] | None
) -> bool:
    """Return True if every meeting occurs on allowed days."""

    if allowed_days is None:
        return True

    allowed = set(allowed_days)

    return all(
        set(meeting.days).issubset(allowed)
        for meeting in section.meetings
    )


def matches_time_range(
    section: Section,
    earliest_start: time | None = None,
    latest_end: time | None = None
) -> bool:
    """Return True if every meeting fits the time range."""

    for meeting in section.meetings:

        if earliest_start is not None:

            if meeting.start_time < earliest_start:
                return False

        if latest_end is not None:

            if meeting.end_time > latest_end:
                return False

    return True


def section_matches_preferences(
    section: Section,
    preferences: SchedulePreferences
) -> bool:
    """Check all hard scheduling preferences."""

    return (
        not section_has_internal_conflicts(section)

        and matches_blocked_times(
            section,
            preferences.blocked_times
        )

        and matches_allowed_days(
            section,
            preferences.allowed_days
        )

        and matches_time_range(
            section,
            preferences.earliest_start,
            preferences.latest_end
        )
    )


def filter_sections(
    courses: list[Course],
    predicate
) -> list[Course]:
    """Keep only sections satisfying a given condition."""

    filtered_courses = []

    for course in courses:

        matching_sections = [
            section
            for section in course.sections
            if predicate(section)
        ]

        if not matching_sections:
            continue

        # Preserve the original catalog
        filtered_course = course.model_copy(deep=True)

        filtered_course.sections = [
            section.model_copy(deep=True)
            for section in matching_sections
        ]

        filtered_courses.append(filtered_course)

    return filtered_courses


def filter_blocked_times(
    courses: list[Course],
    blocked_times: list[Meeting]
) -> list[Course]:

    return filter_sections(
        courses,
        lambda section: matches_blocked_times(
            section,
            blocked_times
        )
    )


def filter_by_days(
    courses: list[Course],
    allowed_days: list[Day] | None
) -> list[Course]:

    return filter_sections(
        courses,
        lambda section: matches_allowed_days(
            section,
            allowed_days
        )
    )


def filter_by_time_range(
    courses: list[Course],
    earliest_start: time | None = None,
    latest_end: time | None = None
) -> list[Course]:

    return filter_sections(
        courses,
        lambda section: matches_time_range(
            section,
            earliest_start,
            latest_end
        )
    )


def apply_filters(
    courses: list[Course],
    preferences: SchedulePreferences
) -> list[Course]:
    """Apply all section-level scheduling constraints."""

    return filter_sections(
        courses,
        lambda section: section_matches_preferences(
            section,
            preferences
        )
    )


# ==========================================
# SCHEDULE-LEVEL CONSTRAINTS
# ==========================================

def calculate_credits(
    schedule: list[ScheduledCourse]
) -> int:
    """Calculate the total scheduled credit hours."""

    return sum(
        item.course.credit_hours
        for item in schedule
    )


def check_credit_range(
    schedule: list[ScheduledCourse],
    min_credits: int,
    max_credits: int
) -> bool:
    """Check whether total credits are within bounds."""

    credits = calculate_credits(schedule)

    return min_credits <= credits <= max_credits


def has_duplicate_courses(
    schedule: list[ScheduledCourse]
) -> bool:
    """Check whether a course appears more than once."""

    course_ids = [
        "".join(item.course.course_id.upper().split())
        for item in schedule
    ]

    return len(course_ids) != len(set(course_ids))


def validate_schedule_constraints(
    schedule: list[ScheduledCourse],
    preferences: SchedulePreferences
) -> list[str]:
    """Return violations of schedule-level constraints."""

    violations = []

    if has_duplicate_courses(schedule):

        violations.append("Duplicate courses")

    if has_schedule_conflicts(schedule):

        violations.append("Schedule contains time conflicts")

    if not check_credit_range(
        schedule,
        preferences.min_credits,
        preferences.max_credits
    ):

        violations.append(
            "Credit hours outside allowed range"
        )

    for item in schedule:

        if not section_matches_preferences(
            item.section,
            preferences
        ):

            violations.append(
                f"{item.course.course_id} violates "
                "scheduling preferences"
            )

    return violations


# demo


def main():

    catalog = CourseCatalog.from_json(SAMPLE_PATH)

    completed = {
        "ECE302",
        "ECE306",
        "ECE312",
        "ECE316",
        "ECE319K",
        "M408C",
        "M408D",
        "M325K",
        "M427J"
    }

    preferences = SchedulePreferences(
        min_credits=12,
        max_credits=16,

        earliest_start="10:00",
        latest_end="15:00",

        blocked_times=[
            Meeting(
                days=["T", "TH"],
                start_time="12:00",
                end_time="13:00"
            )
        ]
    )

    eligible = filter_eligible(
        catalog.get_all_courses(),
        completed,
        semester="Fall 2026"
    )

    filtered = apply_filters(
        eligible,
        preferences
    )

    print("\nFILTERING RESULTS")
    print("-" * 50)

    print(f"Total courses: {len(catalog)}")
    print(f"Eligible courses: {len(eligible)}")
    print(f"After scheduling filters: {len(filtered)}")

    print("\nREMAINING COURSES")
    print("-" * 50)

    for course in filtered:

        print(f"{course.course_id}: {course.title}")

        for section in course.sections:

            for meeting in section.meetings:

                print(
                    f"  {', '.join(meeting.days)} | "
                    f"{meeting.start_time.strftime('%H:%M')} - "
                    f"{meeting.end_time.strftime('%H:%M')}"
                )


if __name__ == "__main__":
    main()
