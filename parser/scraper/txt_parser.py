
import json
import re
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_PATH = PROJECT_ROOT / "data/processed/ece_raw.txt"
OUTPUT_PATH = PROJECT_ROOT / "data/processed/ece_parsed.json"
ISSUES_PATH = PROJECT_ROOT / "data/processed/parse_issues.json"


# Regular expressions

COURSE_PATTERN = re.compile(
    r"^ECE\s+(\d{3}[A-Z]?)\s+(.+)$"
)

SECTION_PATTERN = re.compile(
    r"^•\s*(\d{5})(?:\s+(.*))?$"
)

MEETING_PATTERN = re.compile(
    r"^([MTWFHS]+)\s+"
    r"(\d{3,4}[AP]?)\s*-\s*"
    r"(\d{3,4}[AP]?)"
    r"(?:\s+(.*))?$"
)

PREREQUISITE_PATTERN = re.compile(
    r"\bPrerequisite[s]?:\s*",
    re.IGNORECASE
)


def clean_line(line: str) -> str:
    """Remove whitespace and obvious page artifacts."""

    line = line.strip()

    if not line:
        return ""

    if line.lower().startswith("course unique days"):
        return ""

    # Standalone watermark characters and page numbers
    if re.fullmatch(r"[A-Za-z0-9/\-]{1,3}", line):
        return ""

    return line


def join_text(lines: list[str]) -> str:
    """Join wrapped description lines."""

    text = " ".join(lines)

    # Repair words split across lines by hyphenation
    text = re.sub(r"(?<=\w)-\s+(?=[a-z])", "", text)

    return text.strip()


def split_description(text: str) -> tuple[str, str | None]:
    """Separate description from prerequisite text."""

    match = PREREQUISITE_PATTERN.search(text)

    if match is None:
        return text, None

    description = text[:match.start()].strip()
    prerequisites = text[match.end():].strip()

    return description, prerequisites


def create_course(number: str, title: str) -> dict:
    """Create an intermediate course record."""

    return {
        "course_id": f"ECE{number}",
        "department": "ECE",
        "title": title.strip(),
        "credit_hours": int(number[0]),
        "description_lines": [],
        "sections": [],
        "needs_review": False
    }


def create_section(section_id: str, details: str) -> dict:
    """Create an intermediate section record."""

    return {
        "section_id": section_id,
        "raw_meetings": [details] if details else [],
        "status": "unknown",
        "needs_review": not bool(
            MEETING_PATTERN.fullmatch(details)
        )
    }


def finalize_course(course: dict) -> dict:
    """Convert description lines into text."""

    text = join_text(course.pop("description_lines"))

    description, prerequisites = split_description(text)

    course["description"] = description
    course["prerequisite_text"] = prerequisites

    if not course["sections"]:
        course["needs_review"] = True

    if any(s["needs_review"] for s in course["sections"]):
        course["needs_review"] = True

    return course


def parse_courses(text: str) -> tuple[list[dict], list[dict]]:
    """Parse ECE course blocks and collect parsing issues."""

    courses = []
    issues = []

    current_course = None
    current_section = None

    for line_number, raw_line in enumerate(
        text.splitlines(), start=1
    ):

        line = clean_line(raw_line)

        if not line:
            continue

        # Stop before the next department.
        if line.startswith("ENGINEERING MANAGEMENT PROGRAM"):
            break

        # Detect course headers, including possible
        # watermark prefixes.
        header_candidate = re.search(r"\bECE\s+\d", line)

        if header_candidate and header_candidate.start() <= 4:

            candidate = line[header_candidate.start():]
            course_match = COURSE_PATTERN.fullmatch(candidate)

            if current_course is not None:
                courses.append(finalize_course(current_course))

            current_course = None
            current_section = None

            if course_match is None:
                issues.append({
                    "line": line_number,
                    "reason": "Invalid course header",
                    "text": raw_line
                })
                continue

            number, title = course_match.groups()
            current_course = create_course(number, title)

            if candidate != line:
                current_course["needs_review"] = True

                issues.append({
                    "line": line_number,
                    "reason": "Unexpected course header prefix",
                    "text": raw_line
                })

            continue

        # Ignore content outside ECE course blocks.
        if current_course is None:
            continue

        # Detect new sections.
        if "•" in line:

            candidate = line[line.index("•"):]
            section_match = SECTION_PATTERN.fullmatch(candidate)

            # Reset to prevent attaching a meeting
            # to the previous section by mistake.
            current_section = None

            if section_match is None:
                current_course["needs_review"] = True

                issues.append({
                    "line": line_number,
                    "reason": "Invalid section ID",
                    "text": raw_line
                })
                continue

            section_id, details = section_match.groups()

            current_section = create_section(
                section_id,
                details or ""
            )

            current_course["sections"].append(current_section)

            if candidate != line:
                current_section["needs_review"] = True

            if current_section["needs_review"]:
                issues.append({
                    "line": line_number,
                    "reason": "Section requires review",
                    "text": raw_line
                })

            continue

        # Before the first section, collect description.
        if not current_course["sections"]:
            current_course["description_lines"].append(line)
            continue

        # Additional lecture, discussion, or lab meeting.
        if current_section is not None:

            if MEETING_PATTERN.fullmatch(line):
                current_section["raw_meetings"].append(line)
                continue

            # Preserve suspicious lines instead of guessing.
            current_section["needs_review"] = True

        current_course["needs_review"] = True

        issues.append({
            "line": line_number,
            "course_id": current_course["course_id"],
            "reason": "Unrecognized line after section",
            "text": raw_line
        })

    if current_course is not None:
        courses.append(finalize_course(current_course))

    return courses, issues


def save_json(data: list, path: Path):
    """Save parsed records or issues."""

    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )


def main():

    text = INPUT_PATH.read_text(encoding="utf-8")

    courses, issues = parse_courses(text)

    save_json(courses, OUTPUT_PATH)
    save_json(issues, ISSUES_PATH)

    total_sections = sum(
        len(course["sections"])
        for course in courses
    )

    unique_courses = {
        course["course_id"] for course in courses
    }

    review_count = sum(
        course["needs_review"] for course in courses
    )

    print("\nPARSING SUMMARY")
    print("-" * 40)
    print(f"Course blocks: {len(courses)}")
    print(f"Unique course IDs: {len(unique_courses)}")
    print(f"Total sections: {total_sections}")
    print(f"Course blocks requiring review: {review_count}")
    print(f"Parsing issues: {len(issues)}")

    print(f"\nParsed data: {OUTPUT_PATH}")
    print(f"Parsing issues: {ISSUES_PATH}")


if __name__ == "__main__":
    main()
