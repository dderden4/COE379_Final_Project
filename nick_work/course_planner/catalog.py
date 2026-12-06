
import json
from pathlib import Path

from course_planner.models import Course, Section


PROJECT_ROOT = Path(__file__).resolve().parents[1]

SAMPLE_PATH = PROJECT_ROOT / "data/sample/sample_courses.json"

PROCESSED_PATH = PROJECT_ROOT / "data/processed/courses.json"


def load_courses(path: str | Path) -> list[Course]:
    """Load and validate courses from a JSON file."""

    path = Path(path)

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError("Course JSON must contain a list")

    return [Course.model_validate(item) for item in data]


def save_courses(courses: list[Course], path: str | Path):
    """Save course objects to a JSON file."""

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    data = [
        course.model_dump(mode="json")
        for course in courses
    ]

    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)



class CourseCatalog:
    """Interface for accessing and searching course data."""

    def __init__(self, courses: list[Course]):

        self.courses = courses

        self.validate_catalog()

        self.course_index = {
            course.course_id: course
            for course in courses
        }

        self.section_index = {}

        for course in courses:
            for section in course.sections:

                self.section_index[section.section_id] = (
                    course,
                    section
                )

    @classmethod
    def from_json(cls, path: str | Path):

        courses = load_courses(path)

        return cls(courses)

    # validation

    def validate_catalog(self):
        """Check catalog consistency."""

        course_ids = set()
        section_ids = set()
        semesters = set()

        for course in self.courses:

            semesters.add(course.semester)

            if course.course_id in course_ids:
                raise ValueError(
                    f"Duplicate course ID: {course.course_id}"
                )

            course_ids.add(course.course_id)

            for section in course.sections:

                if section.section_id in section_ids:
                    raise ValueError(
                        f"Duplicate section ID: "
                        f"{section.section_id}"
                    )

                section_ids.add(section.section_id)

        if len(semesters) > 1:
            raise ValueError(
                "Catalog must contain only one semester"
            )



    def get_course(self, course_id: str) -> Course | None:
        """Retrieve a course by its ID."""

        course_id = course_id.upper().replace(" ", "")

        return self.course_index.get(course_id)

    def get_section(
        self,
        section_id: str
    ) -> tuple[Course, Section] | None:

        return self.section_index.get(section_id)

    def get_all_courses(self) -> list[Course]:
        """Return all courses."""

        return self.courses.copy()


    def get_by_department(
        self,
        department: str
    ) -> list[Course]:
        """Return courses from a specific department."""

        department = department.upper().strip()

        return [
            course
            for course in self.courses
            if course.department == department
        ]

    def get_by_semester(
        self,
        semester: str
    ) -> list[Course]:
        """Return courses from a specified semester."""

        return [
            course
            for course in self.courses
            if course.semester.lower() == semester.lower()
        ]

    def get_departments(self) -> list[str]:
        """Return all available departments."""

        return sorted({
            course.department
            for course in self.courses
        })


    def search_courses(self, query: str) -> list[Course]:
        """Search course IDs, titles, and descriptions."""

        query = query.lower().strip()

        if not query:
            return []

        results = []

        for course in self.courses:

            searchable_text = (
                f"{course.course_id} "
                f"{course.title} "
                f"{course.description}"
            ).lower()

            if query in searchable_text:
                results.append(course)

        return results


    def get_statistics(self) -> dict:
        """Return a summary of the catalog."""

        departments = {}

        for course in self.courses:

            department = course.department

            departments[department] = (
                departments.get(department, 0) + 1
            )

        return {
            "total_courses": len(self.courses),
            "total_sections": len(self.section_index),
            "departments": departments,
            "semesters": sorted({
                course.semester
                for course in self.courses
            })
        }

    def __len__(self):
        return len(self.courses)


def main():

    catalog = CourseCatalog.from_json(SAMPLE_PATH)

    print("\nCOURSE CATALOG")
    print("-" * 40)

    print(json.dumps(
        catalog.get_statistics(),
        indent=4
    ))

    print("\nCOURSE LOOKUP")
    print("-" * 40)

    course = catalog.get_course("ECE313")

    if course:
        print(course.model_dump_json(indent=4))

    print("\nSEARCH RESULTS: digital")
    print("-" * 40)

    for course in catalog.search_courses("digital"):
        print(f"{course.course_id}: {course.title}")


if __name__ == "__main__":
    main()
