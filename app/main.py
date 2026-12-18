from __future__ import annotations

import platform
import shutil
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile

from app.jobs import JobManager

app = FastAPI(title="Meeting Minutes Local App")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
UPLOADS_DIR = PROJECT_ROOT / "uploads"
TRANSCRIPTS_DIR = PROJECT_ROOT / "transcripts"
OUTPUT_DIR = PROJECT_ROOT / "output"

job_manager = JobManager()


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


def _safe_name(name: str) -> str:
    cleaned = Path(name).name.strip().replace("\x00", "")
    if not cleaned or cleaned in {".", ".."}:
        raise HTTPException(status_code=400, detail="Tên file không hợp lệ.")
    return cleaned


@app.post("/api/transcribe")
async def transcribe_audio(file: UploadFile = File(...), model: str = Form("large-v3")) -> dict[str, object]:
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    filename = _safe_name(file.filename or "upload.audio")
    target = UPLOADS_DIR / filename
    content = await file.read()
    target.write_bytes(content)
    try:
        job_id = job_manager.start_transcribe(target, model=model, output_dir=TRANSCRIPTS_DIR, project_root=PROJECT_ROOT)
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"job_id": job_id, "status": "running"}


@app.get("/api/jobs/{job_id}")
def job_status(job_id: str) -> dict[str, object]:
    status = job_manager.get_status(job_id)
    if status is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy job.")
    return status
