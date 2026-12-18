from __future__ import annotations

import platform
import shutil

from fastapi import FastAPI

app = FastAPI(title="Meeting Minutes Local App")


def check_ollama() -> tuple[bool, list[str]]:
    """Return (available, model_names). Real check added in Task 4."""
    return False, []


@app.get("/api/health")
def health() -> dict[str, object]:
    ollama_ok, models = check_ollama()
    ffmpeg_ok = shutil.which("ffmpeg") is not None
    return {
        "ok": True,
        "ffmpeg": ffmpeg_ok,
        "ollama": ollama_ok,
        "ollama_models": models,
        "platform": platform.system(),
        "mode_no_ai": not ollama_ok,
    }
