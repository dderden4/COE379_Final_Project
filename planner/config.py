"""Settings. Each one can be overridden with an env var named PLANNER_<NAME>."""
import os


def _get(name: str, default: str) -> str:
    return os.environ.get(f"PLANNER_{name}", default)


# Ollama speaks the OpenAI API at /v1, so swapping providers is just these three values.
BASE_URL = _get("BASE_URL", "http://localhost:11434/v1")
API_KEY = _get("API_KEY", "ollama")  # Ollama ignores the key, but the SDK requires one
CHAT_MODEL = _get("CHAT_MODEL", "qwen3:8b")
EMBED_MODEL = _get("EMBED_MODEL", "nomic-embed-text")

MAX_ATTEMPTS = int(_get("MAX_ATTEMPTS", "3"))
TOP_K = int(_get("TOP_K", "8"))
DEFAULT_MIN_CREDITS = int(_get("DEFAULT_MIN_CREDITS", "12"))
DEFAULT_MAX_CREDITS = int(_get("DEFAULT_MAX_CREDITS", "17"))

# Which catalog file the app and eval load.
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG = _get("CATALOG", os.path.join(_ROOT, "data", "synthetic_catalog.json"))

# Catalogs offered in the app's sidebar picker (label -> file). The first is the default.
CATALOGS = {
    "Practice catalog (10 courses)": CATALOG,
    "UT ECE Spring 2027 (Nick's scraper)": os.path.join(_ROOT, "parser", "data", "ut_catalog_spring2027.json"),
    "Nick's generated sample (20 courses)": os.path.join(_ROOT, "data", "nick_sample_catalog.json"),
}

# Which verifier the app and eval use: "lean" (Victoria's formal verifier) or "python" (reference stand-in).
VERIFIER = _get("VERIFIER", "lean")
LEAN_BINARY = _get("LEAN_BINARY", os.path.join(_ROOT, "formal_methods", ".lake", "build", "bin", "schedule_verifier"))
LEAN_TIMEOUT = float(_get("LEAN_TIMEOUT", "10"))
