from planner.baseline import plan_baseline
from planner.catalog import load_catalog
from tests.fakes import FakeLLM, as_json, text

PREFS = {"completed_courses": ["C101"], "min_credits": 6, "max_credits": 12}


def test_baseline_hallucination_possible():
    fake = FakeLLM([as_json(PREFS), as_json({"section_ids": ["C999-01", "C102-01"]})])
    result = plan_baseline("x", llm=fake, catalog=load_catalog())
    assert result.attempts[0].section_ids == ["C999-01", "C102-01"]
    assert result.status == "no_schedule"   # the baseline never claims verification
    assert result.attempts[0].verification is None


def test_baseline_bad_json():
    result = plan_baseline("x", llm=FakeLLM([as_json(PREFS), text("nope")]), catalog=load_catalog())
    assert result.attempts[0].error
    assert result.attempts[0].section_ids == []


def test_baseline_prompt_has_whole_catalog():
    fake = FakeLLM([as_json(PREFS), as_json({"section_ids": []})])
    plan_baseline("x", llm=fake, catalog=load_catalog())
    assert "C110-02" in fake.calls[1][0]["content"]
