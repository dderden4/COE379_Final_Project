"""Nick's real scraped catalog: UT ECE, Spring 2027 (parser/data/ut_catalog_spring2027.json)."""
import pytest

from planner import config
from planner.catalog import load_catalog
from planner.models import StudentPreferences
from planner.verifier import LeanVerifier, PythonVerifier

UT = "parser/data/ut_catalog_spring2027.json"
VERIFIERS = [pytest.param(PythonVerifier, id="python"),
             pytest.param(LeanVerifier, id="lean", marks=pytest.mark.skipif(
                 not LeanVerifier().available(), reason="Lean verifier not built"))]


def check(verifier, completed, section_ids, lo=3, hi=8):
    prefs = StudentPreferences(completed_courses=completed, min_credits=lo, max_credits=hi)
    return verifier().verify(section_ids, prefs, load_catalog(UT).for_student(completed))


def test_loads_usable_courses():
    cat = load_catalog(UT)
    assert len(cat.courses) == 54          # 67 scraped, 13 skipped: prerequisites couldn't be parsed
    assert len(cat.sections) == 129
    assert "ECE111S" not in cat.courses     # one of the unparseable ones
    assert ["ECE306"] in cat.courses["ECE319K"].prereq_options


@pytest.mark.parametrize("verifier", VERIFIERS)
def test_real_schedule_valid(verifier):
    # ECE319K section 18085 (MW 9:00-10:30 + W 15:00-16:00) for a student who completed ECE306
    assert check(verifier, ["ECE306"], ["18085"]).valid


@pytest.mark.parametrize("verifier", VERIFIERS)
def test_real_schedule_missing_prereq(verifier):
    result = check(verifier, [], ["18085"])
    assert not result.valid
    assert {v.kind for v in result.violations} == {"prereq"}


@pytest.mark.parametrize("verifier", VERIFIERS)
def test_real_schedule_time_conflict(verifier):
    # ECE306 17845 and ECE319K 18125 both meet MW 15:00-16:30
    result = check(verifier, ["ECE306"], ["17845", "18125"])
    assert "time_conflict" in {v.kind for v in result.violations}


def test_catalog_choices_exist():
    assert list(config.CATALOGS)[0].startswith("Practice")      # the default stays the practice catalog
    for path in config.CATALOGS.values():
        assert load_catalog(path).courses
