from __future__ import annotations

import json
import re
import urllib.error
import urllib.request

DEFAULT_BASE_URL = "http://127.0.0.1:11434"
_FENCE_RE = re.compile(r"^```(?:json)?\s*(.*?)\s*```$", re.DOTALL | re.IGNORECASE)


def check_ollama(base_url: str = DEFAULT_BASE_URL) -> tuple[bool, list[str]]:
    try:
        req = urllib.request.Request(f"{base_url.rstrip('/')}/api/tags", method="GET")
        with urllib.request.urlopen(req, timeout=2) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        models = [m.get("name", "") for m in payload.get("models", []) if isinstance(m, dict)]
        return True, [m for m in models if m]
    except Exception:
        return False, []


def generate(model: str, prompt: str, base_url: str = DEFAULT_BASE_URL, timeout: int = 120, json_mode: bool = True) -> str:
    body: dict[str, object] = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.1},
    }
    if json_mode:
        body["format"] = "json"
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url.rstrip('/')}/api/generate",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        raise ConnectionError(f"Không kết nối được Ollama: {exc}") from exc
    except Exception as exc:
        raise RuntimeError(f"Lỗi gọi Ollama: {exc}") from exc
    return str(payload.get("response", ""))


def parse_json_object(raw: str) -> dict[str, object] | None:
    """Đọc JSON dạng object từ phản hồi model (kể cả khi bị bọc markdown/thêm chữ)."""
    text = (raw or "").strip()
    if not text:
        return None
    fenced = _FENCE_RE.match(text)
    if fenced:
        text = fenced.group(1).strip()
    candidates = [text]
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end > start:
        candidates.append(text[start : end + 1])
    for candidate in candidates:
        try:
            value = json.loads(candidate)
        except (ValueError, TypeError):
            continue
        if isinstance(value, dict):
            return value
    return None
