# Nghiên cứu giải pháp có sẵn (Research Existing Solutions)

Ngày nghiên cứu: 2026-12-12. Phạm vi: nghiên cứu tài liệu công khai (README/website/pricing). Không tải binary, không clone repo, không upload dữ liệu họp, không thử dịch vụ trả phí.

> **Đính chính phạm vi pháp lý (13/12/2026)**: các chỗ trong tài liệu này nói "biên bản đúng thể thức NĐ30" là cách diễn đạt **cũ**. Đã xác định lại: NĐ30 chỉ bắt buộc trực tiếp với cơ quan/tổ chức nhà nước và DNNN; biên bản HĐQT công ty thuộc Luật DN phải đối chiếu Điều 157 + 158, và NĐ30 chỉ là **tham chiếu định dạng**. Xem `docs/Nghich_dinh_30_spec.md`.

## Quy ước bằng chứng
- **Verified**: thấy trực tiếp trong tài liệu nguồn được trích dẫn.
- **Claimed**: nhà cung cấp/repo tự tuyên bố, chưa kiểm chứng độc lập.
- **Unverified**: chưa có bằng chứng công khai đủ rõ.
- **Missing**: tài liệu không đề cập / không thấy tính năng.

## A. Sản phẩm thương mại Việt Nam / hướng Việt Nam

| Tiêu chí | NoteX / NoteX Enterprise (SotaX/SotaTek) | Nominute (Clever Academy / VNIS) | Meetleaf (Langkir Labs, app mobile) | Voica (mơ hồ) | Mantis Tech AI Meeting Notes |
|---|---|---|---|---|---|
| Nguồn chính | https://ee.notexapp.com , https://docs.notexapp.com , https://sotatek.com/vi/san-pham-sotatek | https://nominute.app/en , /en/pricing , /en/features | https://langkir.com/product/meetleaf , App Store listing (qua tìm kiếm) | Không xác định được sản phẩm "Voica" chính thức khớp mô tả | https://mantis.vn , https://mantistech.com.vn (snippet tìm kiếm) |
| Trạng thái xác minh | **Verified** có sản phẩm/enterprise; chi tiết sâu một phần **Claimed** | **Verified** có web/app/pricing công khai | **Claimed/Unverified** (website meetleaf.com bị park; app store có nhưng chưa đọc trang store đầy đủ) | **Unverified** | **Unverified** (site công khai mâu thuẫn/nội dung không rõ sản phẩm meeting notes) |
| Tiếng Việt | **Claimed** "hiểu sâu tiếng Việt", "99%+" (marketing) | **Verified** ghi/list tiếng Việt + song ngữ Việt-Anh; 63 ngôn ngữ theo trang chủ | **Claimed** hỗ trợ đa ngôn ngữ (28 ngôn ngữ theo Langkir page snippet) | Unverified | **Claimed** "phiên âm tiếng Việt" (snippet) |
| Tải file audio có sẵn | **Verified** (docs: multi-inputs, PDF/DOCX/TXT/audio) | **Verified** "Upload MP3, M4A or MP4 files up to 2 GB" | **Claimed** import audio/video (Langkir page) | Unverified | Unverified |
| Độ dài / kích thước | Unverified | **Verified** giới hạn theo gói giờ/tháng (Free 120 phút/tháng; upload tối đa 2GB) — không phải "2 giờ/file" rõ ràng | Unverified | Unverified | Unverified |
| Diarization (người nói) | Unverified (không thấy claim rõ) | **Claimed/Partial** transcript có speaker label (trang features có nhắc speaker/language line) — cần kiểm thử | **Claimed** "mark who is speaking" (Langkir) — thủ công? | Unverified | **Claimed** "phân vai người nói" (snippet) |
| Timestamp truy vết | Unverified | **Verified** "every answer a timestamp", bấm mốc nghe lại (trang chủ) | Missing | Unverified | Unverified |
| Tóm tắt AI / trích xuất quyết định-nhiệm vụ-hạn | **Claimed** tóm tắt/biên bản | **Verified** decisions/actions/owner/due date trên UI mẫu; minutes on template | **Claimed** summary/decisions/follow-ups owner+due date | Unverified | **Claimed** "biên bản, action items" (snippet) |
| Xuất DOCX | **Verified** export Word (.docx) / PDF (docs) | **Verified** PDF/Word export (Pro/Business) | **Claimed** Word (.docx)/PDF/Google Docs (Pro) (Langkir/IndieTower snippet) | Unverified | Unverified |
| Mẫu biên bản tùy chỉnh | **Claimed** "tạo biên bản theo mẫu riêng" (enterprise) | **Verified** company template/branding (Business), standard/VN templates | **Claimed** "Official style..." (không rõ custom template doanh nghiệp) | Unverified | Unverified |
| Xử lý local / self-host | **Claimed** Enterprise có lựa chọn triển khai máy chủ riêng/hạ tầng VN (cafef/vtv đưa tin) — cần xác nhận hợp đồng | **Missing** (cloud SaaS; data encrypted stored in Singapore theo trang pricing/security footer) | **Claimed** "transcription runs on the phone..." hoặc Langkir AI (hybrid) — cần kiểm thử | Unverified | **Claimed** "tùy chọn self-host" (vinalink snippet) — chưa xác minh trang chính thức |
| Quyền riêng tư / dữ liệu | **Claimed** kiểm soát dữ liệu là điểm bán Enterprise | **Verified** "Encrypted at rest", "Not used to train AI", lưu Singapore (trang pricing) | **Claimed** "Meetleaf asks permission before anything sent to cloud AI" | Unverified | Unverified |
| Giá | Không công khai (enterprise/contact) | **Verified** Free/179k/349k/890k VND/tháng (năm -2 tháng); VAT riêng | Unverified (app store) | Unverified | Không công khai |
| Phù hợp Nghị định 30/2020/NĐ-CP | **Unverified** (có "định dạng tài liệu Việt Nam" nhưng chưa thấy mapping khoản mục NĐ30) | **Unverified** (có mẫu VN: briefing/board/parents/residents/handover; chưa thấy NĐ30) | **Missing** | Unverified | Unverified |

### Nhận xét nhanh (sản phẩm)
- **Nominute** là ứng dụng thương mại có bằng chứng công khai mạnh nhất cho workflow "ghi âm/tải file → transcript có timestamp → minutes có decision/action/owner → export PDF/Word → template công ty". Nhưng là **cloud SaaS** (Singapore), chưa chứng minh tuân thủ NĐ30/2020, và không phải local/offline.
- **NoteX Enterprise** có dấu hiệu phù hợp bài toán "tiếng Việt + dữ liệu doanh nghiệp + mẫu riêng + Word" nhưng bằng chứng chủ yếu là marketing/tài liệu tổng quan; cần demo/xác nhận self-host, diarization, timestamp, và mapping NĐ30.
- **Meetleaf / Mantis AI Meeting Notes / Voica**: bằng chứng công khai chưa đủ để chọn làm nền tảng. Tên "Voica" cần chủ dự án xác định đúng sản phẩm (kết quả tìm kiếm bị nhiễu với Voicy/VoiceTrack/Voica khác).

## B. Dự án GitHub (đánh giá kỹ thuật sơ bộ)

| Tiêu chí | MICO360 Meetings | jrwray/minutes | mmiretta/meetingnotes | joactr/meeting-assistant |
|---|---|---|---|---|
| Repo | https://github.com/mico360om/MICO360-Meetings | https://github.com/jrwray/minutes | https://github.com/mmiretta/meetingnotes | https://github.com/joactr/meeting-assistant |
| License (đã đọc file) | **Proprietary** (README: "Proprietary — © MICO360"; LICENSE file trả 404) | **MIT** (LICENSE) | **MIT** (LICENSE) | **MIT** (LICENSE, cho source gốc app) |
| Stack | Python + faster-whisper + Ollama; PyAV/ffmpeg; UI desktop/web-like? | Python/FastAPI + faster-whisper + pyannote + Ollama/Claude; local web UI localhost | Flask + faster-whisper + Ollama/OpenAI-compatible + SQLite + Docker; Whisper service riêng | Tauri 2 (Rust) + React + Python engine + workers (Whisper/Parakeet/pyannote...) |
| ASR | faster-whisper, model tiny→large-v3 | faster-whisper large-v3-turbo | Whisper qua faster-whisper service | Whisper/Parakeet/Phonon/Cohere local |
| Diarization | **Claimed** "offline speaker identification (Speaker 1/2/3, beta)" | **Verified** pyannote 3.1 + rename speaker | **Missing** (README nói "Whisper does not identify speakers") | **Verified** mic/system separate + optional pyannote |
| Timestamp | Unverified rõ (có transcript) | **Verified** timestamped transcript, SRT | Unverified | **Verified** citations link back to transcript moment |
| Tóm tắt / trích xuất | **Verified** 5 styles, action items tracker, editable minutes | **Verified** decisions/action items/owner/due date/open questions | **Verified** topics/decisions/owners/deadlines/next steps | **Verified** actions/decisions/risks/important moments with citations |
| Xuất DOCX | **Verified** DOCX/PDF/TXT/Markdown/HTML | **Missing** (TXT/SRT/Markdown/JSON) | **Missing** (Markdown/UI) | **Missing** (Markdown/PDF/SRT) |
| NĐ30/biên bản hành chính VN | **Missing** (generic minutes/company profile) | **Missing** | **Missing** | **Missing** |
| Local/offline | **Verified** "100% local" default (cloud mode optional) | **Verified** local; Claude optional | **Verified** self-host local | **Verified** local-first |
| Windows target | README có build Windows installer (PyInstaller/Inno) | **Verified** Windows-focused (`Start.bat`) | Docker/Linux-friendly; Windows qua Docker/WSL chưa xác minh | **Claimed** "Windows 11 x64 primary"; macOS/Linux experimental |
| AMD GPU / iGPU | **Unverified** (không thấy AMD path; faster-whisper CPU/CUDA) | **Partial** NVIDIA CUDA optional; CPU fallback có; AMD không nêu | CPU/CUDA (docker compose gpu nvidia) | **Partial** NVIDIA CUDA optional pack; CPU có; AMD không nêu |
| Khả năng tái sử dụng với project này | **Không được phép reuse code** (Proprietary). Chỉ dùng làm benchmark UX/tính năng. | **Cao cho pipeline tham chiếu** (MIT) nhưng cần bổ sung DOCX NĐ30, tiếng Việt, AMD/Windows10 | **Trung bình** (MIT, có Docker) nhưng không diarization, không DOCX, summary EN/ES | **Trung bình cho ý tưởng provenance** (MIT) nhưng stack nặng (Tauri/Rust), target Win11, không DOCX |

## C. Khoảng trống chung so với yêu cầu dự án

Không ứng dụng nào được khảo sát chứng minh sẵn:
1. Biên bản cuộc họp **đúng thể thức hành chính Việt Nam** theo Nghị định 30/2020/NĐ-CP (Quốc hiệu/Tiêu ngữ, số/ký hiệu, thể thức, dấu...).
2. Quy tắc nghiệp vụ nội bộ: **không bịa**, tách ý kiến/kết luận, `[CẦN XÁC MINH]`, human-in-the-loop, truy vết timestamp cho từng kết luận/nhiệm vụ.
3. Roster người tham dự cố định + đối chiếu người nói cho cuộc họp HĐQT cụ thể.
4. Chứng minh chạy tốt trên **Windows 10 + AMD RX 6600 XT** (không CUDA NVIDIA) cho file ~2 giờ.

## D. Nguồn đã dùng

- MICO360 README/LICENSE: https://github.com/mico360om/MICO360-Meetings (raw README, LICENSE 404)
- minutes README/LICENSE: https://github.com/jrwray/minutes (raw)
- meetingnotes README/LICENSE: https://github.com/mmiretta/meetingnotes (raw)
- meeting-assistant README/LICENSE: https://github.com/joactr/meeting-assistant (raw)
- Nominute: https://nominute.app/en , https://nominute.app/en/pricing
- NoteX: https://ee.notexapp.com , https://docs.notexapp.com/export-note , https://sotatek.com/vi/san-pham-sotatek
- Meetleaf: https://langkir.com/product/meetleaf (meetleaf.com bị park)
- Mantis: https://mantis.vn , https://mantistech.com.vn (snippet)
- VTV/CafeF về NoteX Enterprise/SotaSpeech (bối cảnh privacy/self-host claim)
- Ngày truy cập: 2026-12-12
