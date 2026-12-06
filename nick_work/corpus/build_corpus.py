
import json
from pathlib import Path

from course_planner.models import Course
from course_planner.catalog import CourseCatalog, SAMPLE_PATH


PROJECT_ROOT = Path(__file__).resolve().parents[1]

OUTPUT_PATH = PROJECT_ROOT / "corpus/course_corpus.json"


def format_prerequisites(
    prerequisites: list[list[str]] | None
) -> str:
    """Convert prerequisite logic into readable text."""

    if prerequisites is None:
        return "Unknown"

    if not prerequisites:
        return "None"

    groups = []

    for group in prerequisites:

        expression = " AND ".join(group)

        if len(group) > 1:
            expression = f"({expression})"

        groups.append(expression)

    return " OR ".join(groups)


def create_document(course: Course) -> dict:
    """Convert a course into a searchable document."""

    prerequisites = format_prerequisites(
        course.prerequisites
    )

    text = (
        f"Course: {course.course_id} - {course.title}\n"
        f"Department: {course.department}\n"
        f"Description: {course.description}\n"
        f"Credit hours: {course.credit_hours}\n"
        f"Prerequisites: {prerequisites}"
    )

    document = {
        "id": course.course_id,

        "text": text,

        "metadata": {
            "course_id": course.course_id,
            "title": course.title,
            "department": course.department,
            "credit_hours": course.credit_hours,
            "semester": course.semester,

            "section_ids": [
                section.section_id
                for section in course.sections
            ]
        }
    }

    return document



def build_corpus(catalog: CourseCatalog) -> list[dict]:
    """Create one document for every course."""

    documents = []

    for course in catalog.get_all_courses():

        document = create_document(course)

        documents.append(document)

    return documents


def save_corpus(
    documents: list[dict],
    path: str | Path
):
    """Save corpus documents to a JSON file."""

    path = Path(path)

    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:

        json.dump(
            documents,
            file,
            indent=4,
            ensure_ascii=False
        )


def load_corpus(path: str | Path) -> list[dict]:
    """Load corpus documents from a JSON file."""

    path = Path(path)

    with path.open("r", encoding="utf-8") as file:

        documents = json.load(file)

    if not isinstance(documents, list):
        raise ValueError(
            "Corpus must contain a list of documents"
        )

    return documents


def main():

    catalog = CourseCatalog.from_json(SAMPLE_PATH)

    documents = build_corpus(catalog)

    save_corpus(documents, OUTPUT_PATH)

    print(f"Generated {len(documents)} documents.")
    print(f"Output: {OUTPUT_PATH}")

    if documents:

        print("\nExample document:")
        print("-" * 40)
        print(documents[0]["text"])


if __name__ == "__main__":
    main()
