from __future__ import annotations

import json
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


def _safe_under(base: Path, user_path: str) -> Path:
    base_resolved = base.resolve()
    candidate = (base_resolved / user_path).resolve()
    if not candidate.is_relative_to(base_resolved):
        raise HTTPException(status_code=400, detail="Đường dẫn không hợp lệ.")
    return candidate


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


@app.get("/api/transcript")
def get_transcript(path: str) -> dict[str, object]:
    target = _safe_under(TRANSCRIPTS_DIR, path)
    if not target.exists() or not target.is_file():
        raise HTTPException(status_code=404, detail="Không tìm thấy transcript.")
    return json.loads(target.read_text(encoding="utf-8"))


@app.post("/api/transcript/reviewed")
def save_reviewed(payload: dict[str, object]) -> dict[str, object]:
    source_raw = payload.get("source_raw")
    segments = payload.get("segments")
    if not isinstance(source_raw, str) or not source_raw.endswith(".raw.json"):
        raise HTTPException(status_code=400, detail="source_raw phải là file *.raw.json.")
    if not isinstance(segments, list):
        raise HTTPException(status_code=400, detail="segments phải là danh sách.")
    raw_path = _safe_under(TRANSCRIPTS_DIR, source_raw)
    if not raw_path.exists():
        raise HTTPException(status_code=404, detail="Không tìm thấy transcript gốc.")
    reviewed_path = raw_path.with_name(raw_path.name.replace(".raw.json", ".reviewed.json"))
    data = json.loads(raw_path.read_text(encoding="utf-8"))
    data["segments"] = segments
    data["reviewed_from"] = raw_path.name
    reviewed_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    try:
        saved = str(reviewed_path.relative_to(PROJECT_ROOT)).replace("\\", "/")
    except ValueError:
        saved = str(reviewed_path)
    return {"saved": saved}
