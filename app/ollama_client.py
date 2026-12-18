from __future__ import annotations

import json
import urllib.error
import urllib.request

DEFAULT_BASE_URL = "http://127.0.0.1:11434"


def check_ollama(base_url: str = DEFAULT_BASE_URL) -> tuple[bool, list[str]]:
    try:
        req = urllib.request.Request(f"{base_url.rstrip('/')}/api/tags", method="GET")
        with urllib.request.urlopen(req, timeout=2) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        models = [m.get("name", "") for m in payload.get("models", []) if isinstance(m, dict)]
        return True, [m for m in models if m]
    except Exception:
        return False, []


def generate(model: str, prompt: str, base_url: str = DEFAULT_BASE_URL, timeout: int = 120) -> str:
    body = json.dumps({"model": model, "prompt": prompt, "stream": False}).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url.rstrip('/')}/api/generate",
        data=body,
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
