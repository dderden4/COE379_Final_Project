"""The only code that talks to the language model.

It uses the standard OpenAI Python SDK pointed at Ollama's OpenAI-compatible
endpoint, so moving to another provider only means changing BASE_URL, API_KEY
and the model names in config.py. Tests swap this class for tests/fakes.FakeLLM.
"""
from openai import OpenAI
from pydantic import BaseModel

from planner import config


class ToolCall(BaseModel):
    id: str = ""     # the call's ID, so the result can be sent back as a "tool" message
    name: str
    arguments: str   # a JSON string, exactly as the model produced it (may be malformed)


class ChatReply(BaseModel):
    content: str = ""
    tool_call: ToolCall | None = None


class LLM:
    def __init__(self, client: OpenAI | None = None, model: str = config.CHAT_MODEL,
                 embed_model: str = config.EMBED_MODEL):
        self.client = client or OpenAI(base_url=config.BASE_URL, api_key=config.API_KEY)
        self.model = model
        self.embed_model = embed_model

    def chat(self, messages: list[dict], *, tools: list[dict] | None = None,
             json_schema: dict | None = None, temperature: float = 0.0,
             seed: int | None = None) -> ChatReply:
        kwargs: dict = {"model": self.model, "messages": messages, "temperature": temperature,
                        # Turns off qwen3's slow "thinking" step on Ollama.
                        "extra_body": {"reasoning_effort": "none"}}
        if seed is not None:
            kwargs["seed"] = seed
        if tools:
            kwargs["tools"] = tools
        if json_schema:
            kwargs["response_format"] = {"type": "json_schema",
                                         "json_schema": {"name": "out", "schema": json_schema}}
        msg = self.client.chat.completions.create(**kwargs).choices[0].message
        call = None
        if msg.tool_calls:
            fn = msg.tool_calls[0].function   # we only ever offer one tool, so use the first call
            call = ToolCall(id=msg.tool_calls[0].id or "", name=fn.name, arguments=fn.arguments or "")
        return ChatReply(content=msg.content or "", tool_call=call)

    def embed(self, texts: list[str]) -> list[list[float]]:
        resp = self.client.embeddings.create(model=self.embed_model, input=texts)
        return [d.embedding for d in resp.data]
