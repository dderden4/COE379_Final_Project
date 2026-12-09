from planner.agent import plan
from planner.catalog import load_catalog
from planner.verifier import PythonVerifier, VerifierError
from tests.fakes import FakeLLM, as_json, text, tool

DEFAULT_PREFS = {"completed_courses": ["C101", "C104", "C108"], "min_credits": 6, "max_credits": 12,
                 "avoid_days": [], "interests": []}


def run(replies, verifier=None, **kw):
    fake = FakeLLM([as_json(DEFAULT_PREFS), *replies])
    result = plan("request", llm=fake, verifier=verifier or PythonVerifier(),
                  catalog=load_catalog(), **kw)
    return result, fake


def test_tc11_revision_succeeds():
    result, fake = run([tool(["C103-01", "C105-01"]), tool(["C102-01", "C105-01"])])
    assert result.status == "verified"
    assert len(result.attempts) == 2
    second_selection_call = fake.calls[2]
    assert "C103 requires C102" in second_selection_call[-1]["content"]
    assert [s.id for s in result.schedule] == ["C102-01", "C105-01"]


def test_tc12_bounded():
    bad = tool(["C103-01"])
    result, fake = run([bad, bad, bad])
    assert result.status == "no_schedule"
    assert result.schedule is None
    assert len(result.attempts) == 3
    assert len(fake.calls) == 1 + 3
    assert result.message == "No valid schedule found after 3 attempts."


def test_tc13_malformed():
    result, _ = run([text("I suggest C102"), tool(["C102-01", "C105-01"])])
    assert result.attempts[0].verification.violations[0].kind == "malformed"
    assert result.status == "verified"


def test_malformed_json_arguments():
    from planner.llm import ChatReply, ToolCall
    broken = ChatReply(tool_call=ToolCall(name="submit_schedule", arguments='{"section_ids": 123}'))
    result, _ = run([broken, tool(["C102-01", "C105-01"])])
    assert result.attempts[0].verification.violations[0].kind == "malformed"


class SpyVerifier(PythonVerifier):
    def __init__(self):
        self.seen = []

    def verify(self, section_ids, prefs, catalog):
        self.seen.append(section_ids)
        return super().verify(section_ids, prefs, catalog)


def test_hallucinated_id_not_verified():
    spy = SpyVerifier()
    result, _ = run([tool(["C999-01"]), tool(["C102-01", "C105-01"])], verifier=spy)
    assert result.attempts[0].verification.violations[0].kind == "unknown_course"
    assert spy.seen == [["C102-01", "C105-01"]]


class BrokenVerifier:
    name = "broken"

    def verify(self, section_ids, prefs, catalog):
        raise VerifierError("lean process crashed")


def test_tc16_verifier_error():
    result, _ = run([tool(["C102-01", "C105-01"])], verifier=BrokenVerifier())
    assert result.status == "error"
    assert result.schedule is None
    assert result.message == "Verifier failed; no schedule is verified."


def test_parse_failure_is_error():
    fake = FakeLLM([text("nope"), text("nope")])
    result = plan("x", llm=fake, verifier=PythonVerifier(), catalog=load_catalog())
    assert result.status == "error"


def test_tc12_impossible_request_literal():
    # Dilynn's TC-12: default record but 31-33 credits. The whole catalog can't reach that
    # without breaking other rules, so every attempt fails and the loop stops at the limit.
    prefs = dict(DEFAULT_PREFS, min_credits=31, max_credits=33)
    biggest = tool(["C102-01", "C105-01", "C106-02", "C107-01", "C109-01", "C110-01"])
    fake = FakeLLM([as_json(prefs), biggest, biggest, biggest])
    result = plan("I want 31 to 33 credit hours", llm=fake, verifier=PythonVerifier(), catalog=load_catalog())
    assert result.status == "no_schedule"
    assert result.schedule is None
    assert len(result.attempts) == 3
    assert all("min_credits" in {v.kind for v in a.verification.violations} for a in result.attempts)
    assert result.message == "No valid schedule found after 3 attempts."


def test_rejection_fed_back_as_tool_result():
    # Regression: feedback used to echo the attempt as plain text "submit_schedule({...})",
    # and the model learned to copy that text instead of making a real tool call.
    result, fake = run([tool(["C103-01", "C105-01"]), tool(["C102-01", "C105-01"])])
    second = fake.calls[2]
    call_msg, tool_msg = second[-2], second[-1]
    assert call_msg["role"] == "assistant"
    assert call_msg["tool_calls"][0]["id"] == "call_1"
    assert call_msg["tool_calls"][0]["function"]["name"] == "submit_schedule"
    assert '"C103-01"' in call_msg["tool_calls"][0]["function"]["arguments"]
    assert tool_msg["role"] == "tool"
    assert tool_msg["tool_call_id"] == "call_1"
    assert "C103 requires C102" in tool_msg["content"]
    assert not any(str(m.get("content", "")).startswith("submit_schedule(") for m in second)
    assert result.status == "verified"


def test_text_reply_fed_back_as_user_message():
    result, fake = run([text("I suggest C102 and C105"), tool(["C102-01", "C105-01"])])
    second = fake.calls[2]
    assert second[-2] == {"role": "assistant", "content": "I suggest C102 and C105"}
    assert second[-1]["role"] == "user"
    assert "must call submit_schedule" in second[-1]["content"]
