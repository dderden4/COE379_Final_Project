import pytest

from planner.catalog import load_catalog
from planner.models import StudentPreferences
from planner.parse import ParseError, parse_request
from tests.fakes import FakeLLM, as_json, text

TC15 = ("I have completed Calculus I, Physics I, and Introduction to Programming. I want to take "
        "between 6 and 12 credit hours and prefer not to have Friday classes.")


def test_parse_tc15():
    reply = {"completed_courses": ["C101", "C104", "C108"], "min_credits": 6, "max_credits": 12,
             "avoid_days": ["F"], "interests": []}
    fake = FakeLLM([as_json(reply)])
    prefs = parse_request(TC15, load_catalog(), fake)
    assert prefs == StudentPreferences(**reply)
    assert "C101: Calculus I" in fake.calls[0][0]["content"]


def test_parse_drops_unknown_course():
    fake = FakeLLM([as_json({"completed_courses": ["C101", "MATH 408C"], "min_credits": 6, "max_credits": 12})])
    assert parse_request("x", load_catalog(), fake).completed_courses == ["C101"]


def test_parse_defaults_when_no_credits():
    prefs = parse_request("x", load_catalog(), FakeLLM([as_json({"completed_courses": []})]))
    assert (prefs.min_credits, prefs.max_credits) == (12, 17)


def test_parse_retries_then_errors():
    fake = FakeLLM([text("not json"), text("not json")])
    with pytest.raises(ParseError):
        parse_request("x", load_catalog(), fake)
    assert len(fake.calls) == 2


def test_parse_min_gt_max_retries():
    good = {"completed_courses": ["C101"], "min_credits": 6, "max_credits": 9}
    fake = FakeLLM([as_json({"min_credits": 15, "max_credits": 12}), as_json(good)])
    assert parse_request("x", load_catalog(), fake) == StudentPreferences(**good)
