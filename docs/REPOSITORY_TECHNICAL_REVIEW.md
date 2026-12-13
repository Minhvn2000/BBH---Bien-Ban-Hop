# Đánh giá kỹ thuật repo GitHub (sơ bộ)

Ngày: 2026-12-12. Phương pháp: đọc README/LICENSE công khai qua webfetch; **không clone, không chạy code, không cài dependency**. Kết luận mức "kiến trúc bề mặt" — cần đọc source thật (sau khi được duyệt) mới xác nhận chi tiết.

## 1. MICO360 Meetings (`mico360om/MICO360-Meetings`)

- **License**: Proprietary — © MICO360 (README). File `LICENSE` không lấy được (404 raw). **Hệ quả**: không fork/copy/modify/redistribute code. Chỉ dùng làm benchmark tính năng/UX.
- **Pipeline** (Verified từ README): input audio/video/doc/image/transcript → faster-whisper (local) → clean/chunk → Ollama local (map-reduce minutes) → editor → export DOCX/PDF/TXT/Markdown/HTML. Có company profiles, prompt library, action-items tracker, history SQLite.
- **ASR**: faster-whisper (`tiny`→`large-v3`), int8, auto-download model. **Claimed** offline.
- **Diarization**: "offline speaker identification (Speaker 1/2/3, beta)" — **Claimed**, không nêu engine.
- **LLM**: Ollama local (llama/qwen/mistral/gemma). Có "MICO360 Cloud" optional (gửi transcript, không gửi audio) — phải tắt cho bài toán bảo mật.
- **DOCX**: **Verified** export DOCX; company profile logo/letterhead/footer. Không thấy mapping NĐ30.
- **Bảo mật**: default local; có cloud opt-in; crash reporter opt-in mở GitHub issue.
- **Hạ tầng**: Python 3.11–3.14, PyAV, `run.py` / PyInstaller+Inno Setup cho Windows. Cấu trúc `mico360/core/*`, `export/*`, `ui/*`.
- **Điểm phù hợp**: gần nhất về UX end-to-end (upload → transcript → minutes → DOCX local).
- **Điểm không phù hợp / rủi ro**: license proprietary; không có NĐ30 template; diarization beta mơ hồ; không bằng chứng AMD/Windows10 cụ thể; không có timestamp-per-conclusion bắt buộc.

## 2. jrwray/minutes

- **License**: MIT (đã đọc LICENSE). **Có thể** tham khảo/khởi tạo từ components nếu giữ copyright + license notice; vẫn phải kiểm license dependency/model (pyannote model cần accept terms HF, Whisper model license riêng).
- **Pipeline** (Verified): `meeting.mp4 → transcript (Whisper) → speakers (pyannote) → summary (Ollama or Claude) → named folder`. FastAPI local UI localhost, queue, drag-drop.
- **ASR**: faster-whisper `large-v3-turbo`, CPU int8/GPU float16, VAD skip silence, custom vocabulary.
- **Diarization**: pyannote `speaker-diarization-3.1` + `segmentation-3.0` (cần HF token + accept terms). Word-level speaker alignment. Rename speaker cập nhật transcript/summary/files.
- **Timestamp**: **Verified** timestamped transcript, SRT, clickable topic timestamps.
- **Summary**: Ollama local hoặc Claude API (chỉ gửi transcript text). JSON có overview/decisions/action items (owner+due)/open questions.
- **Xuất file**: TXT, SRT, Markdown, JSON, optional 16kHz WAV. **Missing DOCX**.
- **Kiến trúc**: `minutes/` (transcribe, device, diarize, summarize, export, jobs, server), `static/` UI, `tests/` pytest fake engines. `Start.bat`.
- **Windows/AMD**: Windows-focused. NVIDIA GPU optional (`uv sync --extra gpu`); CPU fallback. **AMD GPU không được hỗ trợ trực tiếp** (không CUDA). CPU path khả thi trên Ryzen 5 3600/16GB nhưng 2 giờ audio + pyannote CPU có thể chậm (README đo CPU Ryzen 7 7730U: 9 phút audio → ~4 min transcribe + 7.5 min diarize; ước lượng tuyến tính 2 giờ ~ rất lâu, cần đo thực tế).
- **Điểm phù hợp**: MIT; pipeline đúng bài toán; timestamp + diarization + action items có owner/due; local-first; tests.
- **Điểm thiếu**: không DOCX; không template NĐ30; không tiếng Việt-first; không traceability ở mức "mỗi kết luận trích về timestamp bằng schema bắt buộc"; pyannote cần HF terms/token.

## 3. mmiretta/meetingnotes

- **License**: MIT.
- **Pipeline** (Verified): browser record/upload → Flask → faster-whisper service (`POST /transcribe`) → Ollama/OpenAI-compatible summary → SQLite per-user. Background jobs.
- **ASR**: faster-whisper (tiny→large-v3), chọn model/language; ffmpeg convert browser recording.
- **Diarization**: **Missing** ("Whisper does not identify speakers").
- **Ngôn ngữ**: UI/summary EN/ES (`SUMMARY_LANGUAGES` default `en,es`). **Missing Vietnamese** trong mặc định; Whisper hỗ trợ vi nhưng prompt/flow cần kiểm chứng.
- **Xuất file**: UI Markdown/transcript/summary; **Missing DOCX**.
- **Kiến trúc**: `app.py` monolith + `whisper_server.py` + Docker Compose; SQLite; multi-user; CSRF/session; self-host TLS qua reverse proxy.
- **Windows/AMD**: Docker-first (Linux). Chạy trên Windows cần Docker Desktop/WSL2 — thêm lớp phức tạp; AMD GPU không có đường dẫn rõ.
- **Điểm phù hợp**: MIT; self-host; background processing; upload file; editable transcript/summary.
- **Điểm thiếu**: không diarization; không DOCX; không VN/NĐ30; Docker stack nặng cho máy Win10 đơn lẻ.

## 4. joactr/meeting-assistant

- **License**: MIT cho source gốc; model weights/runtime có license riêng (README liệt kê từng model). NVIDIA CUDA pack có license NVIDIA riêng (không MIT).
- **Pipeline** (Verified): capture mic+system (WASAPI) / import? → local ASR workers → diarization (pyannote optional) → transcript/notes → LLM summary/extraction (Ollama/OpenRouter/OpenAI/Anthropic/Gemini/Azure opt-in) → export Markdown/PDF/SRT.
- **ASR**: Whisper/Parakeet/Phonon/Cohere; model download on demand, SHA-256 pinned, signed runtime pack descriptors.
- **Diarization**: mic/system tách sẵn; pyannote optional cho remote speakers. Speaker editable.
- **Provenance**: **Verified điểm mạnh** — actions/decisions/risks cite transcript line; search with transcript evidence.
- **Xuất file**: Markdown/PDF/SRT. **Missing DOCX**.
- **Kiến trúc**: Tauri 2 + React + Rust host + Python engine (SQLite/migrations/contracts) + isolated workers. Rất chặt về security/supply chain.
- **Windows/AMD**: target chính **Windows 11 x64** (beta). NVIDIA GPU optional; **AMD không nêu**. Không khẳng định Windows 10.
- **Điểm phù hợp**: MIT; provenance/citation rất sát yêu cầu "truy vết"; local-first; security-conscious.
- **Điểm thiếu**: nặng để nhúng (Tauri/Rust/Python nhiều lớp); Win11; không DOCX; không NĐ30; cần kiểm chứng ASR tiếng Việt thực tế.

## 5. Ma trận tương thích môi trường đích (đã cho)

Môi trường đích: Windows 10, AMD Ryzen 5 3600, Radeon RX 6600 XT 8GB, RAM 16GB DDR4. Ghi âm ~2 giờ.

| Hạng mục | MICO360 | jrwray/minutes | mmiretta/meetingnotes | joactr/meeting-assistant |
|---|---|---|---|---|
| Windows 10 | Unverified (có installer Windows) | **Likely** (Windows-focused) | Unverified (Docker) | **Risk** (target Win11) |
| AMD RX 6600 XT | Unverified (không CUDA path) | **CPU fallback**; GPU NVIDIA-only | NVIDIA/CUDA compose; CPU possible | NVIDIA optional; CPU possible |
| RAM 16GB | Likely cho model nhỏ/medium | Likely (README low-resource) | Depends Docker+model | Depends model/runtime |
| 2 giờ audio | Unverified | Possible but slow on CPU; cần benchmark | Possible but slow | Possible but cần benchmark |
| Cài đặt đơn giản | Medium (Python/Ollama) | Medium (Python/uv/Ollama) | High (Docker+Whisper+Ollama) | High (Tauri build/runtime packs) |

## 6. Kết luận kỹ thuật

- **Không có repo nào đáp ứng trọn yêu cầu** (đặc biệt NĐ30 + DOCX hành chính VN + local Win10/AMD + traceability bắt buộc).
- **MIT reusable ý tưởng/pattern**: `jrwray/minutes` (pipeline + timestamp + diarization + schema summary), `joactr/meeting-assistant` (citation/provenance UX), `mmiretta/meetingnotes` (self-host Flask pattern) — nhưng chỉ tái dùng ý tưởng/kiến trúc; không copy code khi chưa kiểm tra dependency/model licenses cụ thể.
- **Không reuse code**: MICO360 (Proprietary).
- Với máy hiện tại (đã quan sát: Ryzen 5 3600 6C/12T, 32GB, RX 6600 XT, ffmpeg có sẵn), hướng khả thi nhất là **local CPU + faster-whisper** cho STT, và tự dựng lớp DOCX NĐ30/validation bằng mã mình kiểm soát.
