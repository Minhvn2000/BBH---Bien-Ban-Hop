# Implementation Plan: Đóng gói BBH cho Windows (PyInstaller one-folder)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.
>
> **Trạng thái (25/12/2026):** đã triển khai xong trên Windows; đã xử lý vòng rà soát cuối (pin `constraints.txt`, selftest kiểm VAD/DOCX/onnxruntime, smoke test đóng gói, artifact không zip lồng, bắt lỗi cổng/uvicorn, cảnh báo ffmpeg, ghi rõ giới hạn giấy phép FFmpeg libs qua PyAV). Chưa push/CI run.

**Goal:** Tạo artifact Windows chứa `BBH/BBH.exe` (one-folder) chạy local (UI + STT qua tiến trình con), không cần cài Python; giữ data người dùng ngoài thư mục cài; không nhúng CLI ffmpeg/ffprobe hay model (lưu ý: wheel PyAV vẫn kèm FFmpeg shared libs — xem spec/`docs/third_party_licenses.md`).

**Architecture:** Thêm `app/paths.py` phân biệt dev/frozen; `app/jobs.py` gọi `BBH.exe --transcribe` khi frozen; `app/desktop.py` + `packaging/entry.py` làm entry mở app/selftest/transcribe; `packaging/BBH.spec` gom static + native deps; GitHub Actions build artifact.

**Tech Stack:** Python 3.11, PyInstaller (dev dep), FastAPI/uvicorn, faster-whisper/ctranslate2/onnxruntime/av/tokenizers, python-docx, GitHub Actions `windows-latest`.

**Spec:** `docs/superpowers/specs/2026-12-25-bbh-packaging-design.md`

## Global Constraints

- Local-only: app bind `127.0.0.1`; không upload dữ liệu; không commit dữ liệu thật.
- Không nhúng CLI `ffmpeg`/`ffprobe` hoặc model weights vào gói; ghi rõ gói có thư viện FFmpeg qua PyAV (`av.libs`) và trạng thái giấy phép `[CẦN XÁC MINH]`.
- Dependency mới duy nhất: `pyinstaller>=6.0` trong `requirements-dev.txt` (đã được duyệt); workflow GitHub Actions đã được duyệt. Phiên bản pin trong `constraints.txt`.
- Bản dev giữ nguyên hành vi (data trong repo root); bản frozen ghi vào thư mục dữ liệu người dùng.
- Xuất DOCX vẫn luôn `draft`; không tự gán người nói; raw transcript bất biến.
- Test hiện có (127) phải tiếp tục pass; test mới dùng unittest, không cần dependency test mới.

## Review Focus

- **Path safety & isolation:** frozen không ghi vào `_internal`/Program Files; mọi thư mục ghi nằm dưới data root; endpoint vẫn chặn path traversal; dev vẫn dùng repo root.
- **Frozen STT command:** `build_transcribe_command` trong frozen không nhắc tới `scripts/transcribe.py` hay Python; `BBH.exe --transcribe ...` dispatch đúng tham số và mã thoát; tiến trình con ghi log/raw như cũ.
- **Selftest thực chất:** phải import được `faster_whisper` + `app.main`, thấy đủ 3 file static và ghi thử được vào data dir; thiếu bất kỳ mục nào → exit 1, không chỉ in OK.
- **Server local:** chỉ bind `127.0.0.1`; cổng bận thì fallback cổng trống; `--no-browser` không mở trình duyệt.
- **Đóng gói đủ native assets:** `_internal/app/static`, `faster_whisper/assets/silero_vad_v6.onnx`, DLL/pyd của ctranslate2/onnxruntime/av/tokenizers; không có CLI ffmpeg/model trong gói (nhưng có `av.libs` — xem ghi chú giấy phép).
- **Không rò dữ liệu:** `build/`, `dist/`, zip, `*.reviewed.json`, output thử nghiệm đều gitignored; `git status` trước commit không có audio/transcript/docx thật.

---

## File Structure

- Create: `app/paths.py` — đường dẫn dev/frozen, data root theo OS, resource/static.
- Create: `app/desktop.py` — entry chạy server local, mở browser, selftest, dispatch `--transcribe`.
- Create: `packaging/entry.py` — entry cho PyInstaller (`multiprocessing.freeze_support` + `app.desktop.main`).
- Create: `packaging/BBH.spec` — cấu hình PyInstaller one-folder.
- Create: `requirements-dev.txt` — runtime requirements + `pyinstaller>=6.0`.
- Create: `scripts/__init__.py` — để import `scripts.transcribe` trong frozen.
- Create: `.github/workflows/build-windows.yml` — CI test + build + selftest + zip + artifact.
- Create: `tests/test_paths.py`, `tests/test_jobs.py`, `tests/test_desktop.py`.
- Modify: `app/main.py`, `app/jobs.py`, `.gitignore`, `README.md`.
- Reuse (không viết lại): `scripts/transcribe.py`, `bienban/*`, `app/static/*`.

### Task 1: Đường dẫn dev/frozen

**Files:**
- Create: `app/paths.py`, `tests/test_paths.py`
- Modify: `app/main.py`

**Interfaces:**
- Produces `app.paths`: `APP_NAME = "BBH"`, `is_frozen() -> bool`, `project_root() -> Path`, `resource_root() -> Path`, `user_data_root(platform_name=None, env=None, home=None) -> Path`, `data_root() -> Path`, `static_dir() -> Path`.
- `app.main` module vars: `PROJECT_ROOT` (data root), `UPLOADS_DIR`, `TRANSCRIPTS_DIR`, `OUTPUT_DIR`, `STATIC_DIR`.

- [x] **Step 1: Viết test fail cho paths** (`tests/test_paths.py`)

```python
class TestPaths(unittest.TestCase):
    def test_dev_data_root_is_project_root(self):
        with patch.object(paths, "is_frozen", return_value=False):
            self.assertEqual(paths.data_root(), paths.project_root())

    def test_windows_user_data_uses_localappdata(self):
        base = Path(tempfile.gettempdir()) / "bbh-localappdata"
        root = paths.user_data_root("Windows", env={"LOCALAPPDATA": str(base)}, home=Path(tempfile.gettempdir()))
        self.assertEqual(root, base / "BBH")

    def test_macos_user_data_uses_application_support(self):
        home = Path(tempfile.gettempdir()) / "bbh-home"
        root = paths.user_data_root("Darwin", env={}, home=home)
        self.assertEqual(root, home / "Library" / "Application Support" / "BBH")

    def test_frozen_uses_user_data_and_resource_root(self):
        with tempfile.TemporaryDirectory() as td, patch.object(paths, "is_frozen", return_value=True), patch.object(
            paths, "user_data_root", return_value=Path(td) / "data"
        ), patch.object(sys, "_MEIPASS", td, create=True):
            self.assertEqual(paths.data_root(), Path(td) / "data")
            self.assertEqual(paths.static_dir(), Path(td) / "app" / "static")
```

- [x] **Step 2: Chạy test để thấy fail**

Run: `.\.venv\Scripts\python.exe -m unittest tests.test_paths -v`
Expected: FAIL/ERROR (`app.paths` chưa có).

- [x] **Step 3: Cài `app/paths.py` và nối `app/main.py`**

```python
APP_NAME = "BBH"

def user_data_root(platform_name=None, env=None, home=None) -> Path:
    # Windows: LOCALAPPDATA (fallback APPDATA/AppData\Local)
    # Darwin: ~/Library/Application Support
    # Khác: $XDG_DATA_HOME hoặc ~/.local/share
    # trả về base / "BBH"
```

`app/main.py` thay các hằng path bằng:

```python
from app import paths

PROJECT_ROOT = paths.data_root()
UPLOADS_DIR = PROJECT_ROOT / "uploads"
TRANSCRIPTS_DIR = PROJECT_ROOT / "transcripts"
OUTPUT_DIR = PROJECT_ROOT / "output"
STATIC_DIR = paths.static_dir()
```

- [x] **Step 4: Chạy test paths + API**

Run: `.\.venv\Scripts\python.exe -m unittest tests.test_paths tests.test_app_api -v`
Expected: PASS toàn bộ.

- [x] **Step 5: Commit**

```powershell
git add app/paths.py app/main.py tests/test_paths.py
git commit -m "feat(paths): tach duong dan dev va ban dong goi"
```

### Task 2: Lệnh STT trong tiến trình frozen

**Files:**
- Create: `tests/test_jobs.py`
- Modify: `app/jobs.py`

**Interfaces:**
- Produces `app.jobs.build_transcribe_command(audio_path: Path, model: str, output_dir: Path, project_root: Path, *, frozen: bool | None = None, executable: str | None = None) -> list[str]`.
- `JobManager.start_transcribe(...)` dùng helper này; khi frozen gọi `[BBH.exe, "--transcribe", audio, "--model", model, "--output-dir", output_dir]`.

- [x] **Step 1: Viết test fail cho command**

```python
def test_frozen_uses_exe_transcribe_mode(self):
    cmd = build_transcribe_command(Path("uploads/a.m4a"), "large-v3", Path("transcripts"), Path("data"), frozen=True, executable="BBH.exe")
    self.assertEqual(cmd, ["BBH.exe", "--transcribe", "uploads/a.m4a", "--model", "large-v3", "--output-dir", "transcripts"])

def test_dev_uses_python_and_script(self):
    cmd = build_transcribe_command(Path("uploads/a.m4a"), "large-v3", Path("transcripts"), Path("repo"), frozen=False, executable="python")
    self.assertEqual(cmd[0], "python")
    self.assertEqual(cmd[1], str(Path("repo") / "scripts" / "transcribe.py"))
    self.assertEqual(cmd[-6:], [str(Path("uploads") / "a.m4a"), "--model", "large-v3", "--output-dir", "transcripts"])
```

- [x] **Step 2: Chạy test để thấy fail**

Run: `.\.venv\Scripts\python.exe -m unittest tests.test_jobs -v`
Expected: FAIL (`build_transcribe_command` chưa có).

- [x] **Step 3: Cài helper + dùng trong `start_transcribe`**

- `frozen is None` → `bool(getattr(sys, "frozen", False))`; `executable or sys.executable`.
- Trong `start_transcribe`: tạo `project_root.mkdir(parents=True, exist_ok=True)` trước khi `Popen` (frozen data root có thể chưa tồn tại), thay list `cmd` thủ công bằng `build_transcribe_command(...)`.

- [x] **Step 4: Chạy test jobs + API**

Run: `.\.venv\Scripts\python.exe -m unittest tests.test_jobs tests.test_app_api -v`
Expected: PASS.

- [x] **Step 5: Commit**

```powershell
git add app/jobs.py tests/test_jobs.py
git commit -m "feat(jobs): goi BBH.exe --transcribe khi da dong goi"
```

### Task 3: Desktop launcher, selftest, entry

**Files:**
- Create: `app/desktop.py`, `packaging/entry.py`, `scripts/__init__.py`, `tests/test_desktop.py`

**Interfaces:**
- `app.desktop.main(argv: list[str] | None = None) -> int`.
- `find_available_port(preferred: int, host: str = "127.0.0.1") -> int`.
- `run_server(port: int = 8765, open_browser: bool = True) -> int`.
- `run_selftest(static_dir: Path | None = None, data_dir: Path | None = None, importer=importlib.import_module) -> int`.
- `main(["--transcribe", ...])` → `scripts.transcribe.main(argv[1:])`; `main(["--selftest"])` → `run_selftest()`; `--no-browser`, `--port`.

- [x] **Step 1: Viết test fail** (`tests/test_desktop.py`)

```python
class TestDesktop(unittest.TestCase):
    def test_find_available_port_falls_back_when_busy(self):
        with socket.socket() as busy:
            busy.bind(("127.0.0.1", 0)); busy.listen(1)
            port = desktop.find_available_port(busy.getsockname()[1])
            self.assertNotEqual(port, busy.getsockname()[1])
            self.assertGreater(port, 0)

    def test_run_server_binds_localhost_and_skips_browser(self):
        with patch("app.desktop.uvicorn.run") as run, patch("app.desktop.find_available_port", return_value=9123) as find, patch("app.desktop._start_browser_thread") as start:
            self.assertEqual(desktop.run_server(port=8765, open_browser=False), 0)
        find.assert_called_once_with(8765, "127.0.0.1")
        self.assertEqual(run.call_args.kwargs["host"], "127.0.0.1")
        self.assertEqual(run.call_args.kwargs["port"], 9123)
        start.assert_not_called()

    def test_transcribe_dispatch_passes_remaining_args(self):
        with patch("scripts.transcribe.main", return_value=7) as transcribe_main:
            rc = desktop.main(["--transcribe", "a.m4a", "--model", "tiny"])
        self.assertEqual(rc, 7)
        transcribe_main.assert_called_once_with(["a.m4a", "--model", "tiny"])

    def test_selftest_ok_with_assets_and_writable_data_dir(self):
        # tạo temp static đủ 3 file + data dir; importer giả; redirect_stdout; assert rc==0, "OK" trong output
    def test_selftest_fails_when_static_asset_missing(self):
        # thiếu app.js; assert rc==1 và output nêu file thiếu
```

- [x] **Step 2: Chạy test để thấy fail**

Run: `.\.venv\Scripts\python.exe -m unittest tests.test_desktop -v`
Expected: FAIL/ERROR (`app.desktop` chưa có).

- [x] **Step 3: Cài `app/desktop.py`, `packaging/entry.py`, `scripts/__init__.py`**

- `desktop.py`: `_configure_stdio()` UTF-8 an toàn; `find_available_port` bind thử `(host, preferred)` rồi `(host, 0)` nếu bận; `run_server` gọi `uvicorn.run(app, host="127.0.0.1", port=selected, log_level="info")`, thread nền mở browser sau khi `/api/health` trả 200 (tối đa ~30s); `run_selftest` kiểm tra import `fastapi`, `uvicorn`, `faster_whisper`, `docx`, `app.main`, 3 file UI, ghi/xoá file thử trong data dir; in `BBH selftest: OK` hoặc danh sách lỗi.
- `packaging/entry.py`: thêm repo root vào `sys.path` nếu chạy trực tiếp; `multiprocessing.freeze_support(); raise SystemExit(main())`.
- `scripts/__init__.py`: docstring ngắn.

- [x] **Step 4: Chạy test desktop**

Run: `.\.venv\Scripts\python.exe -m unittest tests.test_desktop -v`
Expected: PASS.

- [x] **Step 5: Commit**

```powershell
git add app/desktop.py packaging/entry.py scripts/__init__.py tests/test_desktop.py
git commit -m "feat(desktop): them launcher local, selftest va entry dong goi"
```

### Task 4: PyInstaller spec, dev deps, build & frozen smoke

**Files:**
- Create: `requirements-dev.txt`, `packaging/BBH.spec`
- Modify: `.gitignore`
- Test: `tests/` (toàn bộ) + chạy `dist/BBH/BBH.exe --selftest` + smoke server/STT.

- [x] **Step 1: Thêm deps & ignore**

`requirements-dev.txt`:

```text
-r requirements.txt
pyinstaller>=6.0
```

`.gitignore` thêm `build/`, `dist/`.

Cài (đã được duyệt):

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

- [x] **Step 2: Viết `packaging/BBH.spec`**

- `ROOT` từ `SPECPATH`; `Analysis([packaging/entry.py], pathex=[ROOT], datas=[(app/static, app/static)] + collect_all/package datas, binaries, hiddenimports=[..., "scripts.transcribe"])`.
- Gom `faster_whisper`, `ctranslate2`, `onnxruntime`, `av`, `tokenizers`, `huggingface_hub` bằng `collect_all`; thêm `copy_metadata` nếu thiếu metadata runtime.
- `EXE(..., name="BBH", console=True, exclude_binaries=True)` + `COLLECT(..., name="BBH")`.

- [x] **Step 3: Build**

Run: `.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean packaging\BBH.spec`
Expected: tạo `dist\BBH\BBH.exe` và `dist\BBH\_internal`.

- [x] **Step 4: Kiểm tra gói**

```powershell
.\dist\BBH\BBH.exe --selftest
# PASS: in "BBH selftest: OK", exit 0
Test-Path dist\BBH\_internal\app\static\index.html
Test-Path dist\BBH\_internal\faster_whisper\assets\silero_vad_v6.onnx
# Không có ffmpeg/model trong dist\BBH
```

Smoke server: chạy `dist\BBH\BBH.exe --no-browser --port <cổng>` nền, gọi `/api/health`, `/`, `/static/app.js`, rồi dừng tiến trình. Smoke STT (nếu model base/medium đã có cache local): chạy `dist\BBH\BBH.exe --transcribe output\clips\...wav --model base --output-dir output\exp\frozen_smoke`; kiểm tra có `.raw.json`, không tải model mới.

- [x] **Step 5: Commit**

```powershell
git add requirements-dev.txt packaging/BBH.spec .gitignore
git commit -m "build: cau hinh PyInstaller one-folder cho BBH"
```

### Task 5: GitHub Actions workflow + README

**Files:**
- Create: `.github/workflows/build-windows.yml`
- Modify: `README.md`

- [x] **Step 1: Viết workflow**

- Trigger `workflow_dispatch` + `push` nhánh `main` theo path code/build.
- `windows-latest`, Python 3.11, cache pip.
- Steps: checkout → setup-python → `pip install -r requirements-dev.txt` → `python -m unittest discover -s tests -t . -v` → `python -m PyInstaller --noconfirm --clean packaging/BBH.spec` → `.\dist\BBH\BBH.exe --selftest` (kiểm tra `$LASTEXITCODE`) → `Compress-Archive -Path dist\BBH -DestinationPath dist\BBH-windows.zip -Force` → `actions/upload-artifact@v4` tên `BBH-windows`, path `dist/BBH-windows.zip`, `if-no-files-found: error`.

- [x] **Step 2: Cập nhật README**

Thêm mục đầu “Bản đóng gói sẵn cho Windows (BBH.exe)”: tải artifact từ Actions, giải nén cả thư mục `BBH`, chạy `BBH.exe`, giữ cửa sổ console; tự mở `http://127.0.0.1:8765` (bận thì cổng khác); cần `ffmpeg` trong PATH; lần STT đầu tải model ~3.1GB; dữ liệu ở `%LOCALAPPDATA%\BBH`; cảnh báo SmartScreen do exe chưa ký số; `--selftest`, `--no-browser`, `--port`; cách build lại bằng PyInstaller; macOS chưa có bản đóng gói trong đợt này; ghi chú license PyInstaller (build-time, bootloader exception), không nhúng CLI ffmpeg/model nhưng nêu rõ thư viện FFmpeg qua PyAV (`[CẦN XÁC MINH]`). Giữ phần cài từ nguồn cho dev.

- [x] **Step 3: Kiểm tra cú pháp YAML + đọc lại README UTF-8**

Run: `.\.venv\Scripts\python.exe -c "import yaml"` chỉ nếu PyYAML có sẵn; nếu không, đọc trực tiếp file và kiểm tra bằng mắt. Kiểm tra `README.md` không mojibake.

- [x] **Step 4: Commit**

```powershell
git add .github/workflows/build-windows.yml README.md
git commit -m "ci: them workflow build Windows va huong dan tai BBH"
```

### Task 6: Kiểm tra cuối

- [x] Chạy toàn bộ test: `.\.venv\Scripts\python.exe -m unittest discover -s tests -t . -v` → tất cả PASS.
- [x] Chạy lại `dist\BBH\BBH.exe --selftest` sau thay đổi cuối (nếu có sửa code thì build lại trước).
- [x] `git status --short` sạch; không có audio/transcript/docx/zip/build lọt vào git; `dist/`, `build/` bị ignore.
- [x] Chưa push nếu chủ dự án chưa yêu cầu; báo rõ commit local + cách push để CI chạy.
