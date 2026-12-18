# Meeting Minutes Local App Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a local localhost web app (Windows/macOS) that lets business staff run the 4-step meeting-minutes workflow: transcribe audio, review transcript, optionally AI-draft structured minutes via local Ollama, and export a draft `.docx`.

**Architecture:** A small FastAPI app serves a single-page local UI and JSON endpoints. The backend reuses existing `bienban/*` pipeline modules (`probe`, `ffmpeg_extract_args`, `MeetingDocument` schema, `render_docx`, serialization) and runs transcription as a background job by spawning the existing `scripts/transcribe.py` CLI. AI summarization is an optional call to a local Ollama HTTP API; when Ollama/model is missing the UI switches to manual form mode.

**Tech Stack:** Python 3.11, FastAPI + uvicorn (approved new deps), faster-whisper/python-docx/ffmpeg (existing), Ollama local HTTP API (external runtime), vanilla HTML/CSS/JS.

**Spec:** `docs/superpowers/specs/2026-12-19-meeting-minutes-app-design.md`

## Global Constraints

- Local-only: never upload audio/transcript/minutes; no cloud API calls. Ollama calls go only to `http://127.0.0.1:11434`.
- New pip deps only `fastapi` and `uvicorn` (user-approved 2026-12-19). Do not add others without approval.
- Raw transcript (`*.raw.json`/`*.raw.txt`) is immutable. Reviewed/edited output is saved as a separate file.
- No speaker auto-assignment; no invented names/titles/numbers/decisions/votes. Unknown => `[CẦN XÁC MINH: ...]`.
- App exports draft only (`*_draft.docx`, watermark/label BẢN NHÁP). Never emit `final`.
- Support Windows + macOS: use `pathlib`, `subprocess`, `shutil.which`; no hardcoded Windows-only paths.
- Reuse before build: use existing `bienban` modules and `scripts/transcribe.py`; do not rewrite STT/DOCX logic.

## Review Focus

- Upload/path handling: a user-selected filename with spaces/non-ascii must not break transcription or export, and endpoints must not read/write outside the project work dirs (`uploads/`, `transcripts/`, `output/`).
- Long-running STT: starting a second transcription while one is running must return a clear error (no silent concurrent overwrite of the same raw output).
- No-AI mode: when Ollama is unreachable, `/api/health` reports it and `/api/summarize` returns a clear 503; the UI still allows manual form fill + export.
- Draft-only safety: exported DOCX filename/content is always draft-labeled even when fields are complete (app has no human-review approval flow).
- Transcript immutability: saving reviewed transcript never overwrites `*.raw.json`; it writes `*.reviewed.json`.

---

## File Structure

- Create: `requirements.txt` — pinned-minimum runtime deps for the app (`fastapi`, `uvicorn`, plus existing `faster-whisper`, `python-docx`).
- Create: `app/__init__.py` — package marker.
- Create: `app/main.py` — FastAPI app, static mount, JSON endpoints, path-safe file helpers.
- Create: `app/jobs.py` — in-memory transcription job registry (one active job), subprocess launch + progress polling.
- Create: `app/ollama_client.py` — small HTTP client for Ollama health/tags/generate (stdlib `urllib.request`, no new dep).
- Create: `app/static/index.html` — single-page UI for the 4-step flow.
- Create: `app/static/app.js` — UI logic (fetch API, poll progress, form state, download).
- Create: `app/static/style.css` — minimal readable styling.
- Create: `scripts/run_app.py` — `python scripts/run_app.py` launcher (uvicorn).
- Create: `tests/test_app_api.py` — API tests with `fastapi.testclient.TestClient`.
- Create: `tests/test_ollama_client.py` — Ollama client tests with mocked `urllib`.
- Modify: `README.md` — Windows/macOS install + run + OpenCode-assisted setup.
- Reuse (no logic rewrite): `scripts/transcribe.py`, `bienban/media.py`, `bienban/transcript.py`, `bienban/schema.py`, `bienban/serialization.py`, `bienban/docx_writer.py`, `bienban/validation.py`.

### Task 1: App Skeleton + Health Check

**Files:**
- Create: `requirements.txt`, `app/__init__.py`, `app/main.py`, `scripts/run_app.py`, `tests/test_app_api.py`
- Test: `tests/test_app_api.py`

**Interfaces:**
- Produces: `app.main.app` (FastAPI); `GET /api/health` -> `{"ok": bool, "ffmpeg": bool, "ollama": bool, "ollama_models": list[str], "platform": str, "mode_no_ai": bool}`.
- Produces: `python scripts/run_app.py` starts uvicorn on `127.0.0.1:8765`.

- [ ] **Step 1: Write the failing test**

```python
from fastapi.testclient import TestClient
from app.main import app

def test_health_reports_no_ai_when_ollama_missing(monkeypatch):
    monkeypatch.setattr("app.main.check_ollama", lambda: (False, []))
    monkeypatch.setattr("app.main.shutil.which", lambda name: "/usr/bin/ffmpeg" if name == "ffmpeg" else None)
    client = TestClient(app)
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["ok"] is True
    assert body["ffmpeg"] is True
    assert body["ollama"] is False
    assert body["mode_no_ai"] is True
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.\.venv\Scripts\python.exe -m unittest tests.test_app_api -v`
Expected: FAIL with import/module error (`app.main` missing).

- [ ] **Step 3: Implement minimal skeleton**

Create `app/main.py` with `app = FastAPI()`, `check_ollama()` stub returning `(False, [])` (real impl in Task 4), and `GET /api/health` using `shutil.which("ffmpeg")` and `platform.system()`. Create `scripts/run_app.py` that runs `uvicorn.run("app.main:app", host="127.0.0.1", port=8765, reload=False)`. Create `requirements.txt` listing `fastapi>=0.115`, `uvicorn>=0.30`, `faster-whisper>=1.0.0`, `python-docx>=1.1.0`.

- [ ] **Step 4: Run test to verify it passes**

Run: `.\.venv\Scripts\python.exe -m unittest tests.test_app_api -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add requirements.txt app/__init__.py app/main.py scripts/run_app.py tests/test_app_api.py
git commit -m "feat(app): add local web app skeleton and health check"
```

### Task 2: Transcription Job (Background, Reuse CLI)

**Files:**
- Create: `app/jobs.py`
- Modify: `app/main.py`
- Test: `tests/test_app_api.py`

**Interfaces:**
- Consumes: `scripts/transcribe.py` CLI and its output convention (`<stem>.raw.json` in output dir).
- Produces: `POST /api/transcribe` (multipart `file`, optional `model`) -> `{"job_id": str, "status": "running"}`; `GET /api/jobs/{job_id}` -> `{"status": "running|done|error", "log_tail": str, "raw_json": str|None, "error": str|None}`.
- Produces: `app.jobs.JobManager.start_transcribe(audio_path, model, output_dir)` returns job id; raises `RuntimeError` if a job is already running.

- [ ] **Step 1: Write the failing tests**

```python
def test_transcribe_rejects_second_job_while_running(monkeypatch, tmp_path):
    # monkeypatch JobManager to report running
    ...

def test_job_status_returns_done_and_raw_path(monkeypatch, tmp_path):
    # monkeypatch subprocess/job state to completed with raw_json path
    ...
```

Assert: second start returns HTTP 409 with clear Vietnamese message; done job returns `status=="done"` and existing `raw_json` path.

- [ ] **Step 2: Run test to verify it fails**

Run: `.\.venv\Scripts\python.exe -m unittest tests.test_app_api -v`
Expected: FAIL (endpoints missing).

- [ ] **Step 3: Implement job manager + endpoints**

`app/jobs.py`: dataclass `Job(id,status,log_tail,raw_json,error,process)`; `JobManager` holds one current job, `start_transcribe(...)` builds command `[sys.executable, "scripts/transcribe.py", audio_path, "--model", model, "--output-dir", out_dir]`, launches with `subprocess.Popen` (cwd=project root, stdout/stderr captured to a log file), refuses if current running. `poll()` updates status by checking `process.poll()` and file existence. `app/main.py`: save upload into `uploads/` using a sanitized filename (`Path(name).name`), return 409 when busy.

- [ ] **Step 4: Run test to verify it passes**

Run: `.\.venv\Scripts\python.exe -m unittest tests.test_app_api -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add app/jobs.py app/main.py tests/test_app_api.py
git commit -m "feat(app): add background transcription job"
```

### Task 3: Transcript Load + Reviewed Save

**Files:**
- Modify: `app/main.py`
- Test: `tests/test_app_api.py`

**Interfaces:**
- Consumes: raw transcript JSON shape produced by `scripts/transcribe.py` (`segments` list with `start/end/text/speaker`).
- Produces: `GET /api/transcript?path=<raw.json>` -> raw JSON payload (path must resolve under `transcripts/`).
- Produces: `POST /api/transcript/reviewed` body `{"source_raw": "...raw.json", "segments": [...]}` -> writes `<stem>.reviewed.json` next to raw (never overwrites raw) and returns `{"saved": str}`.

- [ ] **Step 1: Write the failing tests**

```python
def test_save_reviewed_writes_separate_file(tmp_path):
    # create fake raw.json under transcripts dir; POST reviewed; assert .reviewed.json exists and raw unchanged
    ...

def test_transcript_path_outside_transcripts_rejected(tmp_path):
    ...
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.\.venv\Scripts\python.exe -m unittest tests.test_app_api -v`
Expected: FAIL.

- [ ] **Step 3: Implement path-safe load/save**

Add `safe_under(base, user_path)` helper (resolve + `is_relative_to`). Load JSON with `json.loads(Path.read_text)`. Save reviewed as `raw_path.with_name(raw_path.name.replace('.raw.json','.reviewed.json'))`; return 400 if name doesn't end with `.raw.json`; never write when target is raw.

- [ ] **Step 4: Run test to verify it passes**

Run: `.\.venv\Scripts\python.exe -m unittest tests.test_app_api -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add app/main.py tests/test_app_api.py
git commit -m "feat(app): load raw transcript and save reviewed copy"
```

### Task 4: Ollama Client + Summarize (No-AI Mode)

**Files:**
- Create: `app/ollama_client.py`, `tests/test_ollama_client.py`
- Modify: `app/main.py`, `tests/test_app_api.py`

**Interfaces:**
- Produces: `ollama_client.check_ollama(base_url="http://127.0.0.1:11434") -> tuple[bool, list[str]]` (models).
- Produces: `ollama_client.generate(model, prompt, base_url=...) -> str` (raises `ConnectionError`/`RuntimeError`).
- Produces: `POST /api/summarize` body `{"model": str, "transcript_text": str}` -> `{"draft": dict}` on success; HTTP 503 with clear message when Ollama unavailable.

- [ ] **Step 1: Write the failing tests**

```python
def test_check_ollama_false_on_connection_error(monkeypatch):
    # monkeypatch urllib.request.urlopen to raise URLError
    ...

def test_summarize_returns_503_when_no_ollama(monkeypatch):
    # monkeypatch check_ollama False; POST /api/summarize -> 503
    ...
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.\.venv\Scripts\python.exe -m unittest tests.test_ollama_client tests.test_app_api -v`
Expected: FAIL.

- [ ] **Step 3: Implement minimal client**

Use `urllib.request` (stdlib) to GET `/api/tags` and POST `/api/generate` (`stream: false`). Build prompt by embedding the transcript text and the required JSON shape from `docs/prompt_stage3_extract.md` rules (fields: title/date/time/location/participants/agenda/discussion/conclusions/assignments with evidence). Parse JSON from model output defensively; if parse fails return `{"raw_text": ..., "parse_error": ...}` so user can still edit manually.

- [ ] **Step 4: Run test to verify it passes**

Run: `.\.venv\Scripts\python.exe -m unittest tests.test_ollama_client tests.test_app_api -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add app/ollama_client.py tests/test_ollama_client.py app/main.py tests/test_app_api.py
git commit -m "feat(app): add optional Ollama summarize endpoint"
```

### Task 5: Minutes Export (Draft DOCX)

**Files:**
- Modify: `app/main.py`, `tests/test_app_api.py`
- Reuse: `bienban/schema.py`, `bienban/serialization.py`, `bienban/docx_writer.py`, `bienban/validation.py`

**Interfaces:**
- Produces: `POST /api/export-docx` body = MeetingDocument-shaped JSON -> writes `output/<name>_draft.docx` and returns `{"saved": str, "warnings": list[str]}`.
- Consumes: `bienban.serialization.meeting_document_from_dict`, `bienban.validation.validate_meeting_document`, `bienban.docx_writer.build_meeting_document`, `bienban.docx_writer.save_document`.

- [ ] **Step 1: Write the failing tests**

```python
def test_export_docx_creates_draft_file(tmp_path, monkeypatch):
    # POST minimal MeetingDocument payload; assert response saved path endswith _draft.docx and file exists
    ...

def test_export_docx_rejects_path_escape():
    # filename "../../x" rejected or sanitized
    ...
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.\.venv\Scripts\python.exe -m unittest tests.test_app_api -v`
Expected: FAIL.

- [ ] **Step 3: Implement export endpoint**

Parse payload into `MeetingDocument` using `meeting_document_from_dict`; collect warnings from `validate_meeting_document` (missing required/verify markers) but still allow export as draft. Force output name to `<safe_stem>_draft.docx` under `output/`. Call `build_meeting_document(doc)` then `save_document(document, output_path)`. Never write outside `output/`.

- [ ] **Step 4: Run test to verify it passes**

Run: `.\.venv\Scripts\python.exe -m unittest tests.test_app_api -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add app/main.py tests/test_app_api.py
git commit -m "feat(app): export meeting minutes draft docx"
```

### Task 6: Frontend UI + README + Smoke

**Files:**
- Create: `app/static/index.html`, `app/static/app.js`, `app/static/style.css`
- Modify: `app/main.py` (mount static), `README.md`
- Test: manual smoke + full unit suite

**Interfaces:**
- Produces: `GET /` serves the UI; static assets under `/static/*`.
- UI flow: health banner (ffmpeg/ollama/no-AI mode) -> upload+start STT -> poll job -> load transcript table (edit text/speaker/verify checkbox) -> save reviewed -> optional AI summarize -> minutes form -> export draft docx download/link.

- [ ] **Step 1: Write a failing API test for index**

```python
def test_index_serves_html():
    client = TestClient(app)
    res = client.get("/")
    assert res.status_code == 200
    assert "Biên bản cuộc họp" in res.text
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.\.venv\Scripts\python.exe -m unittest tests.test_app_api -v`
Expected: FAIL.

- [ ] **Step 3: Implement minimal UI**

Serve `index.html` at `/`; mount `app/static`. UI uses `fetch` for the JSON endpoints above, renders segments as an editable table, shows progress log tail, shows "Chế độ không AI" when health says so, and disables summarize button in that mode. Keep JS small and dependency-free.

- [ ] **Step 4: Run all tests**

Run: `.\.venv\Scripts\python.exe -m unittest discover -s tests -t . -v`
Expected: PASS (existing 106 + new tests).

- [ ] **Step 5: Manual smoke (local)**

Run: `.\.venv\Scripts\python.exe scripts\run_app.py`
Expected: browser opens `http://127.0.0.1:8765`, health banner shows; no-AI mode works without Ollama; with ffmpeg+model present STT can start.

- [ ] **Step 6: Update README and commit**

Add Windows/macOS install steps, OpenCode-assisted install note ("đưa link GitHub cho OpenCode và yêu cầu làm theo README"), and run command. Then:

```bash
git add app/static/index.html app/static/app.js app/static/style.css app/main.py README.md
git commit -m "feat(app): add local review UI and setup README"
```

## Notes for Implementer

- Use `FastAPI().mount("/static", StaticFiles(...))` and `FileResponse` for index.
- Sanitize filenames with `Path(upload.filename).name`; generate unique job ids with `uuid4().hex`.
- Do not install deps automatically. If `fastapi` missing, tell user to run `pip install -r requirements.txt` (approved deps).
- Keep UI text Vietnamese and mark draft clearly: "BẢN NHÁP - CẦN NGƯỜI RÀ SOÁT".
- If schema fields needed by form are missing from `MeetingDocument`, add them in a focused follow-up task with tests (do not widen scope silently).
