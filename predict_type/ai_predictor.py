"""
AI-powered command prediction using Grok (xAI) or local Ollama.

Falls back gracefully when no AI backend is available.
"""

import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path

XAI_API_URL = "https://api.x.ai/v1/chat/completions"
OLLAMA_API_URL = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434") + "/api/chat"
DEFAULT_XAI_MODEL = os.environ.get("PRED_AI_MODEL", "grok-3-mini")
DEFAULT_OLLAMA_MODEL = os.environ.get("PRED_OLLAMA_MODEL", "llama3.2:3b")


def _load_grok_auth_key():
    auth_path = Path.home() / ".grok" / "auth.json"
    if not auth_path.exists():
        return None
    try:
        data = json.loads(auth_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    for entry in data.values():
        if isinstance(entry, dict) and entry.get("key"):
            return entry["key"]
    return None


def get_api_key():
    return (
        os.environ.get("XAI_API_KEY")
        or os.environ.get("PRED_AI_KEY")
        or _load_grok_auth_key()
    )


def _parse_command_lines(text: str, limit: int):
    """Extract shell commands from model output."""
    commands = []
    seen = set()
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        line = re.sub(r"^[-*•\d.)]+\s*", "", line)
        line = line.strip("`").strip()
        if not line or line.startswith("#"):
            continue
        if line.lower().startswith(("here", "try", "suggestion", "note:")):
            continue
        if line not in seen:
            seen.add(line)
            commands.append(line)
        if len(commands) >= limit:
            break
    return commands


def _build_prompt(prefix: str, history_sample, cwd: str | None, limit: int):
    history_block = "\n".join(f"- {cmd}" for cmd in history_sample[-30:])
    cwd_line = f"Current directory: {cwd}\n" if cwd else ""
    user_prefix = prefix.strip() or "(empty — suggest useful next commands)"
    return (
        "You predict the next shell command a developer will type.\n"
        "Return ONLY plain shell commands, one per line, no numbering or explanation.\n"
        "Prefer completing the partial input when given. Use bash syntax.\n"
        f"{cwd_line}"
        f"Partial input: {user_prefix}\n"
        f"Recent command history:\n{history_block or '- (none)'}\n"
        f"Suggest up to {limit} likely next commands:"
    )


def _http_post_json(url: str, payload: dict, headers: dict | None = None, timeout: float = 12.0):
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json", **(headers or {})},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def suggest_with_xai(prefix: str, history_sample, limit: int = 5, cwd: str | None = None):
    api_key = get_api_key()
    if not api_key:
        return []

    payload = {
        "model": DEFAULT_XAI_MODEL,
        "temperature": 0.2,
        "max_tokens": 256,
        "messages": [
            {
                "role": "system",
                "content": "You are a shell command autocomplete engine. Output only commands.",
            },
            {"role": "user", "content": _build_prompt(prefix, history_sample, cwd, limit)},
        ],
    }
    try:
        data = _http_post_json(
            XAI_API_URL,
            payload,
            headers={"Authorization": f"Bearer {api_key}"},
        )
        content = data["choices"][0]["message"]["content"]
        return _parse_command_lines(content, limit)
    except (urllib.error.URLError, urllib.error.HTTPError, KeyError, IndexError, json.JSONDecodeError):
        return []


def suggest_with_ollama(prefix: str, history_sample, limit: int = 5, cwd: str | None = None):
    payload = {
        "model": DEFAULT_OLLAMA_MODEL,
        "stream": False,
        "messages": [
            {
                "role": "system",
                "content": "You are a shell command autocomplete engine. Output only commands.",
            },
            {"role": "user", "content": _build_prompt(prefix, history_sample, cwd, limit)},
        ],
    }
    try:
        data = _http_post_json(OLLAMA_API_URL, payload, timeout=20.0)
        content = data.get("message", {}).get("content", "")
        return _parse_command_lines(content, limit)
    except (urllib.error.URLError, urllib.error.HTTPError, json.JSONDecodeError):
        return []


def ai_available():
    if get_api_key():
        return "xai"
    try:
        req = urllib.request.Request(
            os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434") + "/api/tags",
            method="GET",
        )
        with urllib.request.urlopen(req, timeout=1.5):
            return "ollama"
    except (urllib.error.URLError, urllib.error.HTTPError, OSError):
        return None


def ai_suggest(prefix: str, history_sample, limit: int = 5, cwd: str | None = None):
    """Return AI suggestions using the best available backend."""
    if cwd is None:
        cwd = os.getcwd()

    backend = os.environ.get("PRED_AI_BACKEND", "").lower()
    if backend == "ollama":
        return suggest_with_ollama(prefix, history_sample, limit, cwd)
    if backend == "xai":
        return suggest_with_xai(prefix, history_sample, limit, cwd)

    if get_api_key():
        results = suggest_with_xai(prefix, history_sample, limit, cwd)
        if results:
            return results

    return suggest_with_ollama(prefix, history_sample, limit, cwd)