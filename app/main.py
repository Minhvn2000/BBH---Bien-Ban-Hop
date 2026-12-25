from __future__ import annotations

import json
import platform
import shutil
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app import ollama_client, paths
from app.jobs import JobManager
from bienban.docx_writer import build_meeting_document, save_document
from bienban.serialization import meeting_document_from_dict
from bienban.validation import validate_meeting_document

app = FastAPI(title="Biên Bản Họp (BBH)")

PROJECT_ROOT = paths.data_root()
UPLOADS_DIR = PROJECT_ROOT / "uploads"
TRANSCRIPTS_DIR = PROJECT_ROOT / "transcripts"
OUTPUT_DIR = PROJECT_ROOT / "output"

job_manager = JobManager()
STATIC_DIR = paths.static_dir()


def check_ollama() -> tuple[bool, list[str]]:
    """Return (available, model_names)."""
    return ollama_client.check_ollama()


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
    # Windows-illegal and path separators
    for ch in '<>:"/\\|?*':
        cleaned = cleaned.replace(ch, "_")
    cleaned = "".join(ch for ch in cleaned if ord(ch) >= 32).strip().strip(".")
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
    if job_manager.is_running():
        raise HTTPException(status_code=409, detail="Đang có phiên nhận dạng chạy.")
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


@app.post("/api/export-docx")
def export_docx(payload: dict[str, object]) -> dict[str, object]:
    filename = _safe_name(str(payload.get("filename") or "bien_ban"))
    stem = Path(filename).stem
    if not stem or stem in {".", ".."}:
        raise HTTPException(status_code=400, detail="Tên file không hợp lệ.")
    doc_payload = payload.get("document")
    if not isinstance(doc_payload, dict):
        raise HTTPException(status_code=400, detail="Thiếu dữ liệu biên bản (document).")

    doc_payload = dict(doc_payload)
    doc_payload["status"] = "draft"  # app không có luồng phê duyệt; luôn xuất bản nháp
    document = meeting_document_from_dict(doc_payload)
    warnings = validate_meeting_document(document)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = _safe_under(OUTPUT_DIR, f"{stem}_draft.docx")
    built = build_meeting_document(document)
    save_document(built, output_path)
    try:
        saved = str(output_path.relative_to(PROJECT_ROOT)).replace("\\", "/")
    except ValueError:
        saved = str(output_path)
    return {"saved": saved, "warnings": warnings}


@app.post("/api/summarize")
def summarize(payload: dict[str, object]) -> dict[str, object]:
    ok, _models = check_ollama()
    if not ok:
        raise HTTPException(status_code=503, detail="Ollama chưa sẵn sàng. Hãy cài/chạy Ollama hoặc dùng chế độ không AI.")
    model = str(payload.get("model") or "").strip()
    transcript_text = str(payload.get("transcript_text") or "").strip()
    if not model:
        raise HTTPException(status_code=400, detail="Thiếu model Ollama.")
    if not transcript_text:
        raise HTTPException(status_code=400, detail="Thiếu transcript_text.")

    prompt = (
        "Bạn là trợ lý lập biên bản họp HĐQT tiếng Việt. "
        "Chỉ trích xuất thông tin có nguyên văn trong transcript; tuyệt đối không bịa tên, chức vụ, số liệu, quyết định, biểu quyết. "
        "Nếu thiếu hoặc không chắc thì dùng \"[CẦN XÁC MINH]\". "
        "Với participants: chỉ điền tên/chức danh xuất hiện rõ trong transcript; không tự đặt tên giả, nếu không có thì trả về []. "
        "Trả về DUY NHẤT một đối tượng JSON hợp lệ (không bọc markdown, không giải thích thêm) với các khóa: "
        "meeting_title, meeting_date, location, start_time, end_time, "
        "participants (list[{name,title,role}]), agenda (list[string]), "
        "discussion (string), conclusions (list[{content,owner,deadline}]), "
        "assignments (list[{task,owner,deadline}]), needs_review (list[string]).\n\n"
        "TRANSCRIPT:\n" + transcript_text[:120000]
    )
    try:
        raw = ollama_client.generate(model=model, prompt=prompt)
    except ConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    draft = ollama_client.parse_json_object(raw)
    if draft is None:
        return {
            "draft": {
                "raw_text": raw,
                "parse_error": (
                    "AI trả về không đúng định dạng JSON hợp lệ. Nội dung thô được đưa vào ô "
                    "Diễn biến thảo luận để tham khảo; hãy điền thủ công hoặc thử lại với model khác."
                ),
            }
        }
    return {"draft": draft}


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

@app.get("/")
def index() -> FileResponse:
    index_path = STATIC_DIR / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="Chưa có giao diện.")
    return FileResponse(index_path)


if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
