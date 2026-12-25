# Spec: Đóng gói BBH thành app Windows (bản nhẹ)

Ngày: 25/12/2026. Trạng thái: đã chốt hướng với chủ dự án, triển khai bản Windows trước.

## Intent / Why

Nhân sự doanh nghiệp không cài Python/venv mà vẫn chạy được **Biên Bản Họp (BBH)** trên máy mình: mở app, chọn file ghi âm, rà soát transcript, xuất DOCX nháp. Dữ liệu họp vẫn chỉ xử lý local.

## Goals

- Xuất bản **Windows one-folder**: `dist/BBH/BBH.exe` + thư mục `_internal`, nén thành `BBH-windows.zip`.
- Bấm `BBH.exe` để chạy app local: tự mở trình duyệt tới `http://127.0.0.1:<cổng>`; nếu cổng 8765 bận thì tự chọn cổng trống.
- Giữ nguyên pipeline hiện có: FastAPI/UI local, `scripts/transcribe.py`, `faster-whisper` (`large-v3`), `python-docx` xuất **draft-only**.
- Dữ liệu làm việc của bản đóng gói nằm ngoài thư mục cài đặt, theo người dùng:
  - Windows: `%LOCALAPPDATA%\BBH\` (`uploads/`, `transcripts/`, `output/`).
  - macOS (khi dựng sau này): `~/Library/Application Support/BBH/`.
- Có build tự động trên GitHub Actions (`windows-latest`) và artifact tải về được.
- Có `--selftest` để kiểm tra nhanh bản đóng gói trước khi giao.

## Non-goals (bản này)

- Không nhúng `ffmpeg`/`ffprobe` (bản gyan.dev là GPL) — máy đích vẫn cần `ffmpeg` trong `PATH`.
- Không nhúng model STT `large-v3` (~3,1 GB) — lần chạy STT đầu tiên tải model như bản chạy nguồn.
- Không làm MSI/NSIS installer, không ký số code-signing, không auto-update.
- Chưa dựng `.app` macOS trong đợt này (PyInstaller không cross-compile từ Windows; sẽ làm bằng runner `macos-latest` hoặc máy Mac).
- Không thêm luồng phê duyệt `reviewed/final`; app vẫn chỉ xuất `*_draft.docx`.

## Constraints

- Local-only: không upload audio/transcript/biên bản; app chỉ bind `127.0.0.1`.
- Không commit dữ liệu thật (`uploads/`, `transcripts/`, `output/`, audio, DOCX); `build/`, `dist/` bị gitignore.
- Dependency mới đã được duyệt: `pyinstaller` (dev dependency) + GitHub Actions workflow.
- `faster-whisper` 1.2.1, `ctranslate2`, `onnxruntime`, `av`, `tokenizers`, `huggingface_hub` cần được gom đủ khi đóng gói (kể cả asset VAD `silero_vad_v6.onnx`) để STT chạy trong tiến trình con của `BBH.exe`.
- Raw transcript (`*.raw.json`, `*.raw.txt`) bất biến; bản sửa lưu file `*.reviewed.json`.

## Approaches considered

| Hướng | Mô tả | Kết quả |
|---|---|---|
| **A. PyInstaller one-folder, nhẹ (chọn)** | Gói code + Python deps; `ffmpeg` cài ngoài; model tải lần đầu. Windows `.exe` trước, macOS qua GH Actions sau. | Nhanh, ít rủi ro license, vẫn cần ffmpeg trên máy đích. |
| B. Bộ cài offline đầy đủ | Nhúng cả ffmpeg + model. | Rất nặng (vài GB), vướng nghĩa vụ GPL của ffmpeg, build lâu. |
| C. Chỉ script + hướng dẫn cài Python | Không phải `.exe` thật. | Không đáp ứng yêu cầu tự cài của nhân sự. |

### License đã kiểm tra

- PyInstaller: GPL-2.0-or-later kèm **Bootloader Exception** cho phép nhúng bootloader không hạn chế; runtime hooks Apache-2.0/MIT. Nguồn: `https://raw.githubusercontent.com/pyinstaller/pyinstaller/develop/COPYING.txt` (xem 25/12/2026). Chỉ dùng lúc build, không phải dependency runtime của app.
- Không phân phối lại `ffmpeg`/model trong gói.

## Design

### 1. Đường dẫn dev vs bản đóng gói (`app/paths.py`)

- `is_frozen()`: phát hiện `sys.frozen`.
- `resource_root()`: dev = thư mục repo; frozen = `sys._MEIPASS` (thư mục `_internal` của one-folder).
- `static_dir()`: `<resource_root>/app/static`.
- `data_root()`: dev = repo root (giữ nguyên hành vi cũ); frozen = thư mục dữ liệu người dùng theo OS (`%LOCALAPPDATA%\BBH`, `~/Library/Application Support/BBH`, hoặc `$XDG_DATA_HOME/BBH` / `~/.local/share/BBH`).
- `app/main.py` dùng `PROJECT_ROOT = data_root()`, `STATIC_DIR = static_dir()`, các thư mục `uploads/`, `transcripts/`, `output/` dưới `data_root()`; logic API giữ nguyên, test cũ vẫn patch được biến module.

### 2. STT trong tiến trình con (`app/jobs.py`)

- Tách hàm `build_transcribe_command(...)`:
  - Dev: `[python, repo/scripts/transcribe.py, audio, --model, M, --output-dir, D]`.
  - Frozen: `[BBH.exe, --transcribe, audio, --model, M, --output-dir, D]` (không phụ thuộc Python/script rời).
- Giữ nguyên cơ chế một job, log file, kiểm tra `*.raw.json`, mã thoát.

### 3. Điểm vào & mở app (`app/desktop.py`, `packaging/entry.py`)

- `BBH.exe`:
  - Bấm trực tiếp: parse `--port` (mặc định 8765), `--no-browser`; chọn cổng trống trên `127.0.0.1`; mở trình duyệt khi server sẵn sàng; chạy uvicorn với đối tượng `app` (không dựa import string).
  - `BBH.exe --selftest`: kiểm tra import runtime (`fastapi`, `uvicorn`, `faster_whisper`, `docx`, `app.main`), đủ file UI (`index.html`, `app.js`, `style.css`), ghi thử vào thư mục dữ liệu; in kết quả, exit 0/1.
  - `BBH.exe --transcribe ...`: gọi lại `scripts/transcribe.py` (dùng cho job nền).
- `packaging/entry.py` gọi `multiprocessing.freeze_support()` rồi `app.desktop.main()`.
- Bản đầu dùng `console=True` để log STT vào file job và UI hoạt động ổn định; README hướng dẫn giữ cửa sổ console mở khi dùng app.

### 4. Build (`packaging/BBH.spec`, `requirements-dev.txt`)

- PyInstaller one-folder, tên `BBH` (`dist/BBH/BBH.exe` + `_internal`).
- Gom `app/static` vào `app/static` trong bundle.
- Gom đủ package STT: `faster_whisper` (kèm assets VAD), `ctranslate2`, `onnxruntime`, `av`, `tokenizers`, `huggingface_hub`; thêm metadata cần thiết; hidden import `scripts.transcribe`.
- `requirements-dev.txt`: `-r requirements.txt` + `pyinstaller>=6.0`.
- `.gitignore`: thêm `build/`, `dist/`.

### 5. CI & tài liệu

- `.github/workflows/build-windows.yml`: trigger `workflow_dispatch` + push nhánh `main` (theo path code/build) → cài Python 3.11 + deps → chạy test → build spec → `BBH.exe --selftest` → nén `BBH-windows.zip` → upload artifact `BBH-windows`.
- `README.md`: hướng dẫn tải artifact, giải nén, chạy, yêu cầu `ffmpeg`/mạng lần đầu, vị trí dữ liệu, cảnh báo SmartScreen do chưa ký số, cách dùng `--selftest`, cách build lại; ghi rõ macOS chưa có bản đóng gói trong đợt này.

### Luồng dữ liệu khi chạy bản đóng gói

```text
BBH.exe (double-click)
  -> chọn cổng trống 127.0.0.1
  -> FastAPI + UI từ _internal/app/static
  -> dữ liệu ghi vào %LOCALAPPDATA%\BBH\{uploads,transcripts,output}
  -> STT: BBH.exe --transcribe ... (tiến trình con, model tải vào cache HF)
  -> xuất DOCX nháp: %LOCALAPPDATA%\BBH\output\<tên>_draft.docx
```

## Open questions / giới hạn còn lại

- macOS `.app`: cần workflow `macos-latest` hoặc máy Mac; chưa làm trong bản Windows đầu tiên.
- Chưa có code-signing nên SmartScreen/antivirus có thể cảnh báo; README ghi rõ cách kiểm tra nguồn và rủi ro.
- Người dùng vẫn cần cài `ffmpeg`; nếu thiếu, `/api/health` báo `ffmpeg: false` và UI/README hướng dẫn cài.
- Mẫu biên bản chính thức và dữ liệu pháp lý thật vẫn là các điều kiện mở của dự án, không thuộc phạm vi đóng gói.
