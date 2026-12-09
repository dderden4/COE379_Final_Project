"""A scripted stand-in for planner.llm.LLM, so tests never need Ollama."""
import json

from planner.llm import ChatReply, ToolCall


class FakeLLM:
    embed_model = "fake-embed"

    def __init__(self, replies: list[ChatReply] | None = None):
        self.replies = list(replies or [])
        self.calls: list[list[dict]] = []   # the messages sent on each chat() call

    def chat(self, messages, *, tools=None, json_schema=None, temperature=0.0, seed=None):
        self.calls.append([dict(m) for m in messages])
        if not self.replies:
            raise AssertionError("FakeLLM ran out of scripted replies")
        return self.replies.pop(0)

    def embed(self, texts):
        # Deterministic "embedding": letter counts a-z.
        return [[t.lower().count(chr(c)) for c in range(ord("a"), ord("z") + 1)] for t in texts]


def text(content: str) -> ChatReply:
    return ChatReply(content=content)


def as_json(obj) -> ChatReply:
    return ChatReply(content=json.dumps(obj))


def tool(section_ids, rationale="ok") -> ChatReply:
    args = json.dumps({"section_ids": section_ids, "rationale": rationale})
    return ChatReply(tool_call=ToolCall(id="call_1", name="submit_schedule", arguments=args))
