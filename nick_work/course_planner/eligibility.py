
from dataclasses import dataclass, field

from course_planner.models import Course, Section
from course_planner.catalog import CourseCatalog, SAMPLE_PATH


@dataclass
class EligibilityResult:

    course_id: str
    eligible: bool

    reasons: list[str] = field(default_factory=list)

    available_section_ids: list[str] = field(
        default_factory=list
    )

    missing_prerequisites: list[list[str]] = field(
        default_factory=list
    )


def normalize_course_id(course_id: str) -> str:
    """Standardize a course ID."""

    return "".join(course_id.upper().split())


def normalize_completed(
    completed_courses: set[str] | list[str]
) -> set[str]:
    """Standardize the student's completed courses."""

    return {
        normalize_course_id(course_id)
        for course_id in completed_courses
    }


def check_prerequisites(
    prerequisites: list[list[str]] | None,
    completed_courses: set[str] | list[str]
) -> bool:
    """Determine whether prerequisites are satisfied."""

    # Unknown prereqs
    if prerequisites is None:
        return False

    # No prereqs
    if not prerequisites:
        return True

    completed = normalize_completed(completed_courses)

    if any(not group for group in prerequisites):
        return False

    # OR between groups, AND within each group
    return any(
        all(
            normalize_course_id(course_id) in completed
            for course_id in group
        )
        for group in prerequisites
    )


def get_missing_prerequisites(
    prerequisites: list[list[str]] | None,
    completed_courses: set[str] | list[str]
) -> list[list[str]]:
    """Return missing courses for each prerequisite option."""

    if not prerequisites:
        return []

    if any(not group for group in prerequisites):
        return []

    completed = normalize_completed(completed_courses)

    if check_prerequisites(prerequisites, completed):
        return []

    missing_options = []

    for group in prerequisites:

        missing = [
            normalize_course_id(course_id)
            for course_id in group
            if normalize_course_id(course_id) not in completed
        ]

        missing_options.append(missing)

    # Fewest missing prerequisites first
    missing_options.sort(key=len)

    return missing_options



def get_available_sections(
    course: Course,
    allow_waitlisted: bool = False
) -> list[Section]:
    """Return sections with acceptable availability."""

    allowed_statuses = {"open"}

    if allow_waitlisted:
        allowed_statuses.add("waitlisted")

    return [
        section
        for section in course.sections
        if section.status in allowed_statuses
    ]



def check_course_eligibility(
    course: Course,
    completed_courses: set[str] | list[str],
    semester: str | None = None,
    allow_waitlisted: bool = False
) -> EligibilityResult:
    """Evaluate all eligibility requirements for a course."""

    completed = normalize_completed(completed_courses)

    reasons = []
    missing = []

    # 1. Previously completed course
    if normalize_course_id(course.course_id) in completed:

        reasons.append("Course already completed")

    # 2. Semester restriction
    if semester is not None:

        if course.semester.strip().lower() != semester.strip().lower():

            reasons.append("Incorrect semester")

    # 3. Prerequisites
    if course.prerequisites is None:

        reasons.append("Prerequisites unknown")

    elif any(not group for group in course.prerequisites):

        reasons.append("Invalid prerequisite expression")

    elif not check_prerequisites(
        course.prerequisites,
        completed
    ):

        reasons.append("Prerequisites not satisfied")

        missing = get_missing_prerequisites(
            course.prerequisites,
            completed
        )

    # 4. Section availability
    available_sections = get_available_sections(
        course,
        allow_waitlisted
    )

    if not available_sections:

        reasons.append("No available sections")

    # Eligible only if every requirement passes
    return EligibilityResult(
        course_id=course.course_id,
        eligible=len(reasons) == 0,
        reasons=reasons,
        available_section_ids=[
            section.section_id
            for section in available_sections
        ],
        missing_prerequisites=missing
    )


def evaluate_catalog(
    courses: list[Course],
    completed_courses: set[str] | list[str],
    semester: str | None = None,
    allow_waitlisted: bool = False
) -> list[EligibilityResult]:
    """Evaluate every course in the catalog."""

    completed = normalize_completed(completed_courses)

    return [
        check_course_eligibility(
            course,
            completed,
            semester,
            allow_waitlisted
        )
        for course in courses
    ]


def filter_eligible(
    courses: list[Course],
    completed_courses: set[str] | list[str],
    semester: str | None = None,
    allow_waitlisted: bool = False
) -> list[Course]:
    """Return only eligible courses and available sections."""

    eligible_courses = []

    completed = normalize_completed(completed_courses)

    for course in courses:

        result = check_course_eligibility(
            course,
            completed,
            semester,
            allow_waitlisted
        )

        if not result.eligible:
            continue

        available_ids = set(result.available_section_ids)

        # Copy the course instead of modifying the catalog
        eligible_course = course.model_copy(deep=True)

        eligible_course.sections = [
            section
            for section in eligible_course.sections
            if section.section_id in available_ids
        ]

        eligible_courses.append(eligible_course)

    return eligible_courses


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

    results = evaluate_catalog(
        catalog.get_all_courses(),
        completed,
        semester="Fall 2026"
    )

    print("\nCOMPLETED COURSES")
    print("-" * 50)

    for course_id in sorted(completed):
        print(course_id)

    print("\nELIGIBLE COURSES")
    print("-" * 50)

    for result in results:

        if result.eligible:

            course = catalog.get_course(result.course_id)

            print(
                f"{course.course_id}: "
                f"{course.title}"
            )

    print("\nINELIGIBLE COURSES")
    print("-" * 50)

    for result in results:

        if not result.eligible:

            print(
                f"{result.course_id}: "
                f"{', '.join(result.reasons)}"
            )

            if result.missing_prerequisites:

                print(
                    f"  Missing options: "
                    f"{result.missing_prerequisites}"
                )

    eligible = filter_eligible(
        catalog.get_all_courses(),
        completed
    )

    print(
        f"\nEligible: {len(eligible)} / {len(catalog)}"
    )


if __name__ == "__main__":
    main()
