import pytest
from pydantic import ValidationError

from planner.catalog import load_catalog
from planner.models import Meeting, StudentPreferences


def test_loads_ten_courses():
    cat = load_catalog()
    assert len(cat.courses) == 10
    assert "C106-02" in cat.sections


def test_course_of_section():
    cat = load_catalog()
    assert cat.course_of("C102-01").prereqs == ["C101"]


def test_meeting_days():
    m = Meeting(days="TTh", start="09:00", end="10:30")
    assert m.day_set() == {"T", "Th"}
    assert m.minutes() == (540, 630)


def test_prefs_min_gt_max_rejected():
    with pytest.raises(ValidationError):
        StudentPreferences(min_credits=15, max_credits=12)


def test_prefs_defaults():
    p = StudentPreferences()
    assert p.min_credits == 12
    assert p.max_credits == 17
