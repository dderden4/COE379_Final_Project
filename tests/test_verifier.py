"""PythonVerifier against the concrete test cases in docs/concrete_test_inputs.md."""
import pytest

from planner.catalog import load_catalog
from planner.models import StudentPreferences
from planner.verifier import LeanVerifier, PythonVerifier

# Dilynn's concrete cases run against both verifiers. The Lean one is skipped if it hasn't been built.
lean_built = LeanVerifier().available()
VERIFIERS = [
    pytest.param(PythonVerifier, id="python"),
    pytest.param(LeanVerifier, id="lean", marks=pytest.mark.skipif(
        not lean_built, reason="Lean verifier not built (see README)")),
]

DEFAULT = ["C101", "C104", "C108"]
WITH_STATICS = ["C101", "C104", "C106", "C108"]


def s(*course_ids):
    """Course IDs -> their -01 section IDs."""
    return [f"{c}-01" for c in course_ids]


CASES = [
    # id, completed, schedule, expected valid, expected violation kinds (subset)
    ("TC-01", DEFAULT, s("C102", "C105", "C109"), True, set()),
    ("TC-02", DEFAULT, s("C103", "C105"), False, {"prereq"}),
    ("TC-03", DEFAULT, s("C102", "C106"), False, {"time_conflict"}),
    ("TC-04", WITH_STATICS, s("C102", "C105", "C107", "C109", "C110"), False, {"max_credits"}),
    ("TC-05", DEFAULT, s("C102"), False, {"min_credits"}),
    ("TC-06", DEFAULT, s("C102", "C999"), False, {"unknown_course"}),
    ("TC-07", DEFAULT, s("C102", "C105", "C109", "C110"), True, set()),
    ("TC-08", DEFAULT, s("C102", "C105"), True, set()),
    ("TC-09", WITH_STATICS, s("C107", "C109"), True, set()),
    ("TC-10", DEFAULT, s("C102", "C103", "C106", "C107", "C110"), False,
     {"prereq", "time_conflict", "max_credits"}),
]


@pytest.mark.parametrize("verifier", VERIFIERS)
@pytest.mark.parametrize("tc,completed,schedule,valid,kinds", CASES, ids=[c[0] for c in CASES])
def test_concrete_cases(tc, completed, schedule, valid, kinds, verifier):
    prefs = StudentPreferences(completed_courses=completed, min_credits=6, max_credits=12)
    result = verifier().verify(schedule, prefs, load_catalog())
    found = {v.kind for v in result.violations}
    assert result.valid is valid
    if valid:
        assert found == set()
    else:
        assert kinds <= found
    if tc in {"TC-02", "TC-03", "TC-04", "TC-05"}:
        assert found == kinds  # single-violation cases report only that violation


def test_duplicate_course():
    prefs = StudentPreferences(completed_courses=DEFAULT, min_credits=6, max_credits=12)
    result = PythonVerifier().verify(["C106-01", "C106-02", "C102-01"], prefs, load_catalog())
    assert "duplicate_course" in {v.kind for v in result.violations}


def test_messages_are_specific():
    prefs = StudentPreferences(completed_courses=DEFAULT, min_credits=6, max_credits=12)
    result = PythonVerifier().verify(s("C103", "C105"), prefs, load_catalog())
    assert result.violations[0].message == "C103 requires C102, which is not completed"


def test_conflict_days_in_week_order():
    prefs = StudentPreferences(completed_courses=DEFAULT, min_credits=6, max_credits=12)
    result = PythonVerifier().verify(s("C102", "C106"), prefs, load_catalog())
    assert result.violations[0].message == "C102-01 and C106-01 overlap on M/W/F 10:00-10:30"


@pytest.mark.parametrize("verifier", VERIFIERS)
def test_tc14_unmet_optional_preference_still_valid(verifier):
    # Optional preferences (avoid Friday) never decide validity; C102 meets MWF.
    prefs = StudentPreferences(completed_courses=DEFAULT, min_credits=6, max_credits=12, avoid_days=["F"])
    result = verifier().verify(s("C102", "C105"), prefs, load_catalog())
    assert result.valid is True
    assert result.violations == []
