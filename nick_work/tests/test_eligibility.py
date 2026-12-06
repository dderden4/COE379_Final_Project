
import pytest

from course_planner.catalog import CourseCatalog
from course_planner.generate_sample_data import generate_courses

from course_planner.eligibility import (
    check_prerequisites,
    get_missing_prerequisites,
    get_available_sections,
    check_course_eligibility,
    filter_eligible,
    evaluate_catalog
)


@pytest.fixture
def catalog():
    return CourseCatalog(generate_courses())


# ==========================================
# PREREQUISITE TESTS
# ==========================================

def test_no_prerequisites():

    assert check_prerequisites([], set())


def test_unknown_prerequisites():

    assert not check_prerequisites(None, set())


def test_single_prerequisite():

    assert check_prerequisites(
        [["ECE312"]],
        {"ECE312"}
    )


def test_missing_prerequisite():

    assert not check_prerequisites(
        [["ECE312"]],
        set()
    )


def test_and_satisfied():

    assert check_prerequisites(
        [["ECE312", "M325K"]],
        {"ECE312", "M325K"}
    )


def test_and_not_satisfied():

    assert not check_prerequisites(
        [["ECE312", "M325K"]],
        {"ECE312"}
    )


def test_or_satisfied():

    assert check_prerequisites(
        [["ECE312"], ["ECE319K"]],
        {"ECE319K"}
    )


def test_or_not_satisfied():

    assert not check_prerequisites(
        [["ECE312"], ["ECE319K"]],
        {"ECE306"}
    )


def test_complex_prerequisites():

    assert check_prerequisites(
        [
            ["ECE313", "ECE319K"],
            ["ECE313", "ECE312"]
        ],
        {"ECE313", "ECE312"}
    )


def test_normalized_ids():

    assert check_prerequisites(
        [["ECE312"]],
        {"ece 312"}
    )


def test_invalid_empty_group():

    assert not check_prerequisites(
        [[]],
        set()
    )


def test_missing_options():

    missing = get_missing_prerequisites(
        [
            ["ECE313", "ECE319K"],
            ["ECE313", "ECE312"]
        ],
        {"ECE313"}
    )

    assert missing == [
        ["ECE319K"],
        ["ECE312"]
    ]


# ==========================================
# COURSE ELIGIBILITY TESTS
# ==========================================

def test_eligible_course(catalog):

    course = catalog.get_course("ECE460M")

    result = check_course_eligibility(
        course,
        {"ECE316"}
    )

    assert result.eligible
    assert result.reasons == []


def test_completed_course(catalog):

    course = catalog.get_course("ECE460M")

    result = check_course_eligibility(
        course,
        {"ECE316", "ECE460M"}
    )

    assert not result.eligible

    assert "Course already completed" in result.reasons


def test_ineligible_course(catalog):

    course = catalog.get_course("ECE460M")

    result = check_course_eligibility(
        course,
        set()
    )

    assert not result.eligible

    assert result.missing_prerequisites == [
        ["ECE316"]
    ]


def test_wrong_semester(catalog):

    course = catalog.get_course("ECE460M")

    result = check_course_eligibility(
        course,
        {"ECE316"},
        semester="Spring 2027"
    )

    assert not result.eligible
    assert "Incorrect semester" in result.reasons


def test_closed_section(catalog):

    course = catalog.get_course("ECE460M")

    course.sections[0].status = "closed"

    result = check_course_eligibility(
        course,
        {"ECE316"}
    )

    assert not result.eligible
    assert "No available sections" in result.reasons


def test_waitlisted_section(catalog):

    course = catalog.get_course("ECE460M")

    course.sections[0].status = "waitlisted"

    assert get_available_sections(course) == []

    assert len(
        get_available_sections(
            course,
            allow_waitlisted=True
        )
    ) == 1


# ==========================================
# CATALOG FILTERING TESTS
# ==========================================

def test_filter_eligible(catalog):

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

    eligible = filter_eligible(
        catalog.get_all_courses(),
        completed
    )

    ids = {
        course.course_id
        for course in eligible
    }

    assert len(eligible) == 13

    assert "ECE460M" in ids
    assert "ECE360N" in ids
    assert "ECE325" not in ids
    assert "ECE445S" not in ids

    assert ids.isdisjoint(completed)


def test_evaluate_catalog(catalog):

    results = evaluate_catalog(
        catalog.get_all_courses(),
        set()
    )

    assert len(results) == 24


def test_filter_preserves_catalog(catalog):

    course = catalog.get_course("ECE460M")

    closed_section = course.sections[0].model_copy(
        deep=True
    )

    closed_section.section_id = "99999"
    closed_section.status = "closed"

    course.sections.append(closed_section)

    eligible = filter_eligible(
        [course],
        {"ECE316"}
    )

    assert len(eligible) == 1

    # Filtered course contains only the open section
    assert len(eligible[0].sections) == 1

    # Original course remains unchanged
    assert len(course.sections) == 2
