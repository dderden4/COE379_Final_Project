"""The UI shows a clear message, not a traceback, when Ollama or a model is unavailable."""
from pathlib import Path

import httpx2 as httpx  # the HTTP library the openai SDK uses
import openai
from streamlit.testing.v1 import AppTest

from planner.llm import LLM

APP = str(Path(__file__).resolve().parent.parent / "app.py")
REQ = httpx.Request("POST", "http://localhost:11434/v1/chat/completions")


def _run_with_error(monkeypatch, exc):
    def boom(self, *a, **kw):
        raise exc
    monkeypatch.setattr(LLM, "chat", boom)
    at = AppTest.from_file(APP, default_timeout=30)
    at.run()
    at.button[0].click().run()
    return at


def test_ollama_down_message(monkeypatch):
    at = _run_with_error(monkeypatch, openai.APIConnectionError(request=REQ))
    assert not at.exception
    assert "Can't reach Ollama" in at.error[0].value


def test_model_missing_message(monkeypatch):
    exc = openai.NotFoundError("model 'qwen3:8b' not found",
                               response=httpx.Response(404, request=REQ), body=None)
    at = _run_with_error(monkeypatch, exc)
    assert not at.exception
    assert "Model not available" in at.error[0].value
