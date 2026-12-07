import re
from datetime import time

from .data_models import Meeting, Section, Course
from .config import SEMESTER
from scraper.txt_parser import MEETING_PATTERN
from .prerequisites import parse_prerequisites

LOCATION_PATTERN = re.compile(
    r"^([A-Z]{2,6}\s+\d[\d.A-Z-]*)"
    r"(?:\s+|$)"
)

INSTRUCTOR_PATTERN = re.compile(
    r"^[A-Z][A-Z '\-]+,\s*[A-Z][A-Z .'\-]*$"
)

def normalize_days(raw_days: str) -> list[str]:
    """Convert UT meeting days into a list."""

    raw_days = raw_days.upper().strip()

    days = re.findall(r"TH|M|T|W|F|S", raw_days)

    if not days or "".join(days) != raw_days:
        raise ValueError(f"Invalid meeting days: {raw_days}")

    if len(days) != len(set(days)):
        raise ValueError(f"Duplicate meeting days: {raw_days}")

    return days

def parse_time_components(raw_time: str):
    """Extract hour, minute and optional AM/PM suffix."""

    match = re.fullmatch(
        r"(\d{1,2})(\d{2})([AP]?)",
        raw_time.strip().upper()
    )

    if match is None:
        raise ValueError(f"Invalid time: {raw_time}")

    hour, minute, suffix = match.groups()

    hour = int(hour)
    minute = int(minute)

    if not 1 <= hour <= 12:
        raise ValueError(f"Invalid hour: {raw_time}")

    if not 0 <= minute <= 59:
        raise ValueError(f"Invalid minute: {raw_time}")

    return hour, minute, suffix

def possible_times(raw_time: str) -> list[int]:
    """Return possible times in minutes after midnight."""

    hour, minute, suffix = parse_time_components(raw_time)

    am = (hour % 12) * 60 + minute
    pm = am + 12 * 60

    if suffix == "A":
        return [am]

    if suffix == "P":
        return [pm]

    return [am, pm]

def normalize_time_range(
    raw_start: str,
    raw_end: str
) -> tuple[time, time]:

    start_candidates = possible_times(raw_start)
    end_candidates = possible_times(raw_end)

    _, _, end_suffix = parse_time_components(raw_end)

    # In the observed UT format, an ending time
    # without a suffix indicates morning or noon.
    if not end_suffix:
        end_candidates = [
            end for end in end_candidates
            if 0 < end <= 12 * 60
        ]

    valid_ranges = []

    for start in start_candidates:
        for end in end_candidates:

            duration = end - start

            # Reject implausible or overnight meetings.
            if 0 < duration <= 6 * 60:
                valid_ranges.append((start, end))

    if len(valid_ranges) != 1:
        raise ValueError(
            f"Ambiguous or invalid time range: "
            f"{raw_start} - {raw_end}"
        )

    start, end = valid_ranges[0]

    return (
        time(start // 60, start % 60),
        time(end // 60, end % 60)
    )

def parse_meeting_details(
    details: str | None
) -> tuple[str | None, str | None]:

    if not details:
        return None, None

    details = details.strip()

    location = None
    instructor = None

    location_match = LOCATION_PATTERN.match(details)

    if location_match:
        location = location_match.group(1)
        details = details[location_match.end():].strip()

    if details:

        if INSTRUCTOR_PATTERN.fullmatch(details):
            instructor = details

        else:
            raise ValueError(
                f"Unrecognized meeting details: {details}"
            )

    return location, instructor

def parse_meeting(
    raw_meeting: str
) -> tuple[Meeting, str | None]:

    match = MEETING_PATTERN.fullmatch(
        raw_meeting.strip()
    )

    if match is None:
        raise ValueError(
            f"Invalid meeting: {raw_meeting}"
        )

    days, raw_start, raw_end, details = match.groups()

    start_time, end_time = normalize_time_range(
        raw_start,
        raw_end
    )

    location, instructor = parse_meeting_details(
        details
    )

    meeting = Meeting(
        days=normalize_days(days),
        start_time=start_time,
        end_time=end_time,
        location=location
    )

    return meeting, instructor

def normalize_section(raw_section: dict) -> Section:

    if raw_section.get("needs_review", False):
        raise ValueError("Section requires manual review")

    raw_meetings = raw_section.get("raw_meetings", [])

    if not raw_meetings:
        raise ValueError("Section has no meeting times")

    meetings = []
    instructors = []

    for raw_meeting in raw_meetings:

        meeting, instructor = parse_meeting(raw_meeting)

        meetings.append(meeting)

        if instructor and instructor not in instructors:
            instructors.append(instructor)

    return Section(
        section_id=raw_section["section_id"],
        instructor=(
            "; ".join(instructors)
            if instructors else None
        ),
        status=raw_section.get("status", "unknown"),
        meetings=meetings
    )

def normalize_course(
    raw_course: dict,
    issues: list[dict]
) -> Course | None:

    course_id = raw_course["course_id"]
    sections = []

    for raw_section in raw_course["sections"]:

        try:
            section = normalize_section(raw_section)
            sections.append(section)

        except ValueError as error:

            issues.append({
                "course_id": course_id,
                "section_id": raw_section["section_id"],
                "reason": str(error)
            })

    if not sections:

        issues.append({
            "course_id": course_id,
            "reason": "No valid sections"
        })

        return None

    title = raw_course["title"]

    description = (
        raw_course.get("description") or title
    ).strip() or title

    # Temporary conservative behavior.
    raw_prerequisites = raw_course.get(
    "prerequisite_text")

    prerequisites = parse_prerequisites(
    raw_course.get("prerequisite_text"),
    raw_course["course_id"])

    if prerequisites is None:
        issues.append({
            "course_id": course_id,
            "reason": "Unparsed prerequisites",
            "text": raw_prerequisites
        })

    return Course(
        course_id=course_id,
        department=raw_course["department"],
        title=title,
        description=description,
        credit_hours=raw_course["credit_hours"],
        semester=SEMESTER,
        prerequisites=prerequisites,
        sections=sections
    )

if __name__ == "__main__":

    import json
    from .config import PROCESSED_DIR

    input_path = PROCESSED_DIR / "ece_parsed.json"
    output_path = PROCESSED_DIR / "ece_normalized.json"
    issues_path = PROCESSED_DIR / "normalize_issues.json"

    raw_courses = json.loads(
        input_path.read_text(encoding="utf-8")
    )

    courses = []
    issues = []

    for raw_course in raw_courses:

        try:
            course = normalize_course(raw_course, issues)

            if course is not None:
                courses.append(
                    course.model_dump(mode="json")
                )

        except ValueError as error:

            issues.append({
                "course_id": raw_course["course_id"],
                "reason": str(error)
            })

    output_path.write_text(
        json.dumps(courses, indent=4),
        encoding="utf-8"
    )

    issues_path.write_text(
        json.dumps(issues, indent=4),
        encoding="utf-8"
    )

    print("\nNORMALIZATION SUMMARY")
    print("-" * 40)

    print(f"Input course blocks: {len(raw_courses)}")
    print(f"Normalized course blocks: {len(courses)}")
    print(f"Skipped course blocks: {len(raw_courses) - len(courses)}")

    print(
        f"Sections kept: "
        f"{sum(len(c['sections']) for c in courses)}"
    )

    print(f"Normalization issues: {len(issues)}")
    print(f"Output: {output_path}")

