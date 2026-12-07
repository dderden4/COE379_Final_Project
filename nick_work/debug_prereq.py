import json
from course_planner.config import PROCESSED_DIR

from course_planner.prerequisites import (
    parse_prerequisites
)


courses = json.loads(
    (PROCESSED_DIR / "ece_parsed.json")
    .read_text(encoding="utf-8")
)

for course in courses:

    raw = course.get("prerequisite_text")

    prerequisites = parse_prerequisites(
    raw.get("prerequisite_text"),
    raw["course_id"])

    if parsed is None:

        print(f"\n{course['course_id']}")
        print(f"Title: {course['title']}")
        print(f"Raw: {raw!r}")