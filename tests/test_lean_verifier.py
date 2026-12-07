"""LeanVerifier: the adapter that runs Victoria's Lean verifier as a subprocess."""
import json
import stat

import pytest

from planner.catalog import load_catalog
from planner.models import StudentPreferences
from planner.verifier import LeanVerifier, VerifierError

PREFS = StudentPreferences(completed_courses=["C101", "C104", "C108"], min_credits=6, max_credits=12)


def fake_binary(tmp_path, script: str):
    """A stand-in executable so these tests don't need Lean installed."""
    p = tmp_path / "fake_verifier"
    p.write_text("#!/bin/sh\n" + script + "\n")
    p.chmod(p.stat().st_mode | stat.S_IEXEC)
    return str(p)


def test_request_matches_victorias_format():
    req = LeanVerifier.build_request(["C102-01"], PREFS, load_catalog())
    assert req["student"] == {"completedCourses": ["C101", "C104", "C108"], "minCredits": 6, "maxCredits": 12}
    assert req["candidateSchedule"] == ["C102-01"]
    c102 = next(c for c in req["catalog"] if c["sectionId"] == "C102-01")
    assert c102 == {"sectionId": "C102-01", "courseId": "C102", "creditHours": 3, "prerequisites": ["C101"],
                    "meetings": [{"day": 1, "startTime": 600, "endTime": 660},
                                 {"day": 3, "startTime": 600, "endTime": 660},
                                 {"day": 5, "startTime": 600, "endTime": 660}]}
    tth = next(c for c in req["catalog"] if c["sectionId"] == "C104-01")
    assert [m["day"] for m in tth["meetings"]] == [2, 4]


def test_messages_map_to_violation_kinds():
    kinds = LeanVerifier.to_violations([
        "C103 is missing prerequisite C102", "Total credits (3) below minimum (6)",
        "Total credits (15) above maximum (12)", "C102 conflicts with C106",
        "Duplicate course: C106", "Schedule contains an unknown section ID", "Something new"])
    assert [v.kind for v in kinds] == ["prereq", "min_credits", "max_credits", "time_conflict",
                                       "duplicate_course", "unknown_course", "other"]
    assert kinds[0].courses == ["C103"]
    assert kinds[0].message == "C103 is missing prerequisite C102"


def test_valid_reply(tmp_path):
    v = LeanVerifier(binary=fake_binary(tmp_path, 'cat >/dev/null; echo \'{"valid":true,"violations":[]}\''))
    result = v.verify(["C102-01", "C105-01"], PREFS, load_catalog())
    assert result.valid is True
    assert result.verifier_name == v.name


def test_request_is_one_line_on_stdin(tmp_path):
    out = tmp_path / "seen.json"
    v = LeanVerifier(binary=fake_binary(tmp_path, f'head -n 1 > {out}; echo \'{{"valid":true,"violations":[]}}\''))
    v.verify(["C102-01"], PREFS, load_catalog())
    assert json.loads(out.read_text())["candidateSchedule"] == ["C102-01"]


@pytest.mark.parametrize("script", [
    'cat >/dev/null; echo "not json"',                                                # unreadable output
    'cat >/dev/null; echo \'{"valid":false,"violations":["Invalid input: offset 0"]}\'',  # rejected our input
    'cat >/dev/null; echo \'{"valid":true,"violations":["C102 conflicts with C106"]}\'',  # contradicts itself
    'cat >/dev/null; exit 3',                                                         # crashed
], ids=["garbage", "invalid-input", "contradiction", "crash"])
def test_bad_replies_raise(tmp_path, script):
    with pytest.raises(VerifierError):
        LeanVerifier(binary=fake_binary(tmp_path, script)).verify(["C102-01"], PREFS, load_catalog())


def test_timeout_raises(tmp_path):
    v = LeanVerifier(binary=fake_binary(tmp_path, "sleep 5"), timeout=0.5)
    with pytest.raises(VerifierError):
        v.verify(["C102-01"], PREFS, load_catalog())


def test_missing_binary_raises(tmp_path):
    with pytest.raises(VerifierError, match="lake build"):
        LeanVerifier(binary=str(tmp_path / "nope")).verify(["C102-01"], PREFS, load_catalog())
