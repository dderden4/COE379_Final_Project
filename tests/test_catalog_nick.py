"""Loading Nick's scraper format (docs/catalog_format.md) into the planner's Catalog."""
import json

from planner.agent import plan
from planner.catalog import load_catalog
from planner.models import StudentPreferences
from planner.parse import parse_request
from planner.verifier import PythonVerifier
from tests.fakes import FakeLLM, as_json, tool

NICK_COURSE = {
    "course_id": "ECE445S", "department": "ECE", "title": "Real-Time DSP Lab",
    "description": "Digital signal processing on embedded hardware.", "credit_hours": 4,
    "semester": "Fall 2026", "prerequisites": [["ECE313", "ECE319K"], ["ECE313", "ECE312"]],
    "sections": [{"section_id": "10014", "instructor": None, "status": "open",
                  "meetings": [{"days": ["T", "TH"], "start_time": "11:00:00", "end_time": "12:15:00",
                                "location": None}]}],
}
UNKNOWN_PREREQS = dict(NICK_COURSE, course_id="ECE999", prerequisites=None,
                       sections=[dict(NICK_COURSE["sections"][0], section_id="19999")])


def write(tmp_path, payload):
    p = tmp_path / "catalog.json"
    p.write_text(json.dumps(payload))
    return p


def test_converts_fields(tmp_path):
    cat = load_catalog(write(tmp_path, [NICK_COURSE]))
    c = cat.courses["ECE445S"]
    assert (c.name, c.credits, c.description) == ("Real-Time DSP Lab", 4, "Digital signal processing on embedded hardware.")
    m = cat.sections["10014"].meetings[0]
    assert (m.days, m.start, m.end) == ("TTh", "11:00", "12:15")
    assert m.day_set() == {"T", "Th"}


def test_wrapped_format_with_titles(tmp_path):
    cat = load_catalog(write(tmp_path, {"semester": "Fall 2026", "courses": [NICK_COURSE],
                                        "course_titles": {"ECE312": "Software Design"}}))
    assert cat.titles["ECE312"] == "Software Design"
    assert "ECE445S" in cat.courses


def test_null_prereqs_excluded(tmp_path):
    cat = load_catalog(write(tmp_path, [NICK_COURSE, UNKNOWN_PREREQS]))
    assert "ECE999" not in cat.courses
    assert "19999" not in cat.sections


def test_or_prereqs_resolved_per_student(tmp_path):
    cat = load_catalog(write(tmp_path, [NICK_COURSE]))
    took_second_route = cat.for_student(["ECE313", "ECE312"])
    assert took_second_route.courses["ECE445S"].prereqs == ["ECE313", "ECE312"]
    took_neither = cat.for_student([])
    assert took_neither.courses["ECE445S"].prereqs == ["ECE313", "ECE319K"]   # first route
    assert cat.courses["ECE445S"].prereqs == ["ECE313", "ECE319K"]            # original unchanged


def test_known_ids_include_prereqs_not_offered(tmp_path):
    cat = load_catalog(write(tmp_path, [NICK_COURSE]))
    assert {"ECE445S", "ECE313", "ECE319K", "ECE312"} <= cat.known_ids()


def test_parse_keeps_completed_course_not_offered(tmp_path):
    cat = load_catalog(write(tmp_path, [NICK_COURSE]))
    fake = FakeLLM([as_json({"completed_courses": ["ECE312", "NOPE1"], "min_credits": 3, "max_credits": 6})])
    prefs = parse_request("x", cat, fake)
    assert prefs.completed_courses == ["ECE312"]
    assert "ECE312" in fake.calls[0][0]["content"]


def test_plan_verifies_second_prereq_route(tmp_path):
    cat = load_catalog(write(tmp_path, [NICK_COURSE]))
    prefs = {"completed_courses": ["ECE313", "ECE312"], "min_credits": 3, "max_credits": 6}
    result = plan("x", llm=FakeLLM([as_json(prefs), tool(["10014"])]), verifier=PythonVerifier(), catalog=cat)
    assert result.status == "verified"


def test_nick_sample_file_loads():
    cat = load_catalog("data/nick_sample_catalog.json")
    assert len(cat.courses) == 20
    assert cat.courses["ECE445S"].prereq_options == [["ECE313", "ECE319K"], ["ECE313", "ECE312"]]
