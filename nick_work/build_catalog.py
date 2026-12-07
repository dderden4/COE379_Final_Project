import json
from datetime import datetime
from collections import Counter

from course_planner.config import (
    SEMESTER,
    PDF_PATH,
    RAW_TEXT_PATH,
    PARSED_JSON_PATH,
    ISSUES_PATH,
    PROCESSED_DIR,
    OUTPUT_PATH
)

from scraper.pdf_parser import extract_pdf_text
from scraper.txt_parser import parse_courses
from course_planner.normalize import normalize_course
from course_planner.data_models import Catalog, Course

def save_json(data, path):
    """Save data as a formatted JSON file."""

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    path.write_text(
        json.dumps(
            data,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

def build_course_titles(
    courses: list[Course],
    raw_courses: list[dict]
) -> dict[str, str]:

    titles = {}

    # Include titles from all extracted courses.
    for raw_course in raw_courses:

        course_id = raw_course["course_id"]

        titles.setdefault(course_id,raw_course["title"].strip() or course_id)

    # Include every prerequisite course.
    for course in courses:

        for alternative in course.prerequisites or []:

            for course_id in alternative:

                if course_id not in titles:
                    titles[course_id] = course_id

    return dict(sorted(titles.items()))

def normalize_courses(
    raw_courses: list[dict],
    issues: list[dict]
) -> list[Course]:

    courses = []

    for raw_course in raw_courses:

        try:
            course = normalize_course(
                raw_course,
                issues
            )

            if course is not None:
                courses.append(course)

        except ValueError as error:

            issues.append({
                "course_id": raw_course["course_id"],
                "reason": str(error)
            })

    return courses

def print_summary(
    raw_courses,
    courses,
    parse_issues,
    normalize_issues
):

    raw_sections = sum(
        len(course["sections"])
        for course in raw_courses
    )

    final_sections = sum(
        len(course.sections)
        for course in courses
    )

    null_prerequisites = sum(
        course.prerequisites is None
        for course in courses
    )

    print("\nCATALOG SUMMARY")
    print("-" * 50)

    print(f"Semester: {SEMESTER}")

    print(f"Raw course blocks: {len(raw_courses)}")
    print(f"Courses exported: {len(courses)}")

    print(
        f"Course blocks skipped: "
        f"{len(raw_courses) - len(courses)}"
    )

    print(f"Raw sections: {raw_sections}")
    print(f"Sections exported: {final_sections}")

    print(
        f"Sections skipped: "
        f"{raw_sections - final_sections}"
    )

    print(
        f"Courses with null prerequisites: "
        f"{null_prerequisites}"
    )

    print(
        f"Courses with usable prerequisites: "
        f"{len(courses) - null_prerequisites}"
    )

    print(f"Parsing issues: {len(parse_issues)}")
    print(f"Normalization issues: {len(normalize_issues)}")

    print("\nNORMALIZATION ERROR BREAKDOWN")
    print("-" * 50)

    counts = Counter(
        issue["reason"]
        for issue in normalize_issues
    )

    for reason, count in counts.most_common(10):
        print(f"{count:4} | {reason}")

def remove_duplicate_courses(
    courses: list[Course],
    issues: list[dict]
) -> list[Course]:

    seen = set()
    unique_courses = []

    for course in courses:

        if course.course_id in seen:

            issues.append({
                "course_id": course.course_id,
                "reason": "Duplicate course removed"
            })

            print(f"Removed duplicate: {course.course_id}")
            continue

        seen.add(course.course_id)
        unique_courses.append(course)

    return unique_courses

def main():

    print(f"Building UT catalog for {SEMESTER}")

    # Extract PDF text

    print("\n[1/5] Extracting PDF text...")

    text = extract_pdf_text(PDF_PATH)

    RAW_TEXT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    RAW_TEXT_PATH.write_text(
        text,
        encoding="utf-8"
    )

    # Parse  

    print("\n[2/5] Parsing course blocks...")

    raw_courses, parse_issues = parse_courses(text)

    save_json(raw_courses, PARSED_JSON_PATH)
    save_json(parse_issues, ISSUES_PATH)

    # Normalize 

    print("\n[3/5] Normalizing courses...")

    normalize_issues = []

    courses = normalize_courses(
        raw_courses,
        normalize_issues
    )

    courses = remove_duplicate_courses(
    courses,
    normalize_issues)

    save_json(
        [
            course.model_dump(mode="json")
            for course in courses
        ],
        PROCESSED_DIR / "ece_normalized.json"
    )

    save_json(
        normalize_issues,
        PROCESSED_DIR / "normalize_issues.json"
    )

    print_summary(
        raw_courses,
        courses,
        parse_issues,
        normalize_issues
    )

    if not courses:
        raise RuntimeError(
            "No valid courses. Catalog export aborted."
        )

    # Build and validate catalog

    print("\n[4/5] Validating catalog...")

    course_titles = build_course_titles(
        courses,
        raw_courses
    )

    catalog = Catalog(
        semester=SEMESTER,
        source=PDF_PATH.name,
        scraped_at=datetime.now(),
        courses=courses,
        course_titles=course_titles
    )

    # Export final JSON
    

    print("\n[5/5] Exporting catalog...")

    save_json(
        catalog.model_dump(mode="json"),
        OUTPUT_PATH
    )

    print("\nCATALOG EXPORT COMPLETE")
    print("-" * 50)
    print(f"Output: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()