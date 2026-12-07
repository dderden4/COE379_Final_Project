from planner.catalog import load_catalog
from planner.models import StudentPreferences
from planner.retrieve import retrieve
from tests.fakes import FakeLLM


def test_excludes_completed():
    prefs = StudentPreferences(completed_courses=["C101", "C104", "C108"])
    result = retrieve("anything", prefs, load_catalog(), FakeLLM())
    assert not {c.id for c in result} & {"C101", "C104", "C108"}


def test_respects_k():
    assert len(retrieve("anything", StudentPreferences(), load_catalog(), FakeLLM(), k=3)) == 3


def test_ranks_by_similarity():
    fake = FakeLLM()
    fake.embed_model = "one-hot"  # separate cache entry from the letter-count fake
    # One-hot fake embedding: only texts mentioning "Physics" point the same way as the query.
    fake.embed = lambda texts: [[1.0, 0.0] if "physics" in t.lower() else [0.0, 1.0] for t in texts]
    prefs = StudentPreferences(completed_courses=["C104"], interests=["physics"])
    result = retrieve("I like physics", prefs, load_catalog(), fake)
    assert result[0].id == "C105"
