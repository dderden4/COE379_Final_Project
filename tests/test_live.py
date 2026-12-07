"""Live smoke test against a running Ollama. Run with: uv run pytest -m ollama -s"""
import urllib.request

import pytest

from planner import config
from planner.agent import plan
from planner.catalog import load_catalog
from planner.llm import LLM
from planner.verifier import make_verifier

TC15 = ("I have completed Calculus I, Physics I, and Introduction to Programming. I want to take "
        "between 6 and 12 credit hours and prefer not to have Friday classes.")


def _ollama_up() -> bool:
    try:
        urllib.request.urlopen(f"{config.BASE_URL}/models", timeout=2)
        return True
    except OSError:
        return False


@pytest.mark.ollama
def test_live_tc15():
    if not _ollama_up():
        pytest.skip(f"Ollama not reachable at {config.BASE_URL}")
    catalog = load_catalog()
    result = plan(TC15, llm=LLM(), verifier=make_verifier(), catalog=catalog)
    print("\nprefs:", result.preferences)
    for a in result.attempts:
        print(f"attempt {a.n}: {a.section_ids} ->",
              [v.message for v in a.verification.violations] if a.verification else a.error)
    print("status:", result.status, "|", result.message)
    assert set(result.preferences.completed_courses) == {"C101", "C104", "C108"}
    assert result.status in {"verified", "no_schedule"}
    for a in result.attempts:
        assert set(a.section_ids) <= set(catalog.sections) or not a.verification.valid
