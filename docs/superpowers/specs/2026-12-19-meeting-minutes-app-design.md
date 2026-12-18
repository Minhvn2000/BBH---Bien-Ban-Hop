# Spec: App biên bản cuộc họp (local, self-install)

## Intent / Why
- Người dùng: nhân sự doanh nghiệp (không kỹ thuật) tự thao tác trên máy của họ; tác giả phần mềm giao qua GitHub link và người dùng tự cài theo README (có thể nhờ OpenCode phía họ chạy theo hướng dẫn).
- Mục tiêu: từ file ghi âm cuộc họp nội bộ (tiếng Việt) tạo được **transcript có mốc giờ** và **biên bản HĐQT .docx dạng BẢN NHÁP** để người phụ trách rà soát.
- Thành công = người dùng cài được và tự chạy được hết quy trình trên máy mình, không cần tác giả thao tác hộ.

## Goals
- Hỗ trợ quy trình 4 bước: (1) nhận file ghi âm, (2) chuyển giọng nói thành transcript, (3) AI tóm tắt/điền cấu trúc biên bản nháp, (4) rà soát và xuất Word theo thể thức tham chiếu NĐ30.
- Chạy **local/offline** cho dữ liệu cuộc họp; không upload audio/transcript/nội dung họp.
- Có bước rà soát bắt buộc (sửa transcript, gán người nói, xác nhận trường còn thiếu) trước khi xuất.
- Hỗ trợ **Windows + macOS**.
- Phân phối qua GitHub + README rõ ràng (có thể dùng OpenCode để làm theo README).

## Non-goals (bản đầu)
- Không đóng gói .exe/.app 1-click.
- Không nhận dạng người nói tự động (diarization) và không tự gán tên người nói.
- Không đồng bộ cloud, không tài khoản, không multi-user.
- Không tự xuất bản `final` và không tuyên bố cuộc họp/nghị quyết hợp lệ.

## Anti-goals (thất bại dù “chạy được”)
- App tự bịa tên/chức vụ/số liệu/quyết định/biểu quyết hoặc tự gán người nói.
- Gửi dữ liệu họp ra dịch vụ ngoài mà không có xác nhận.
- Cho phép xuất bản “chính thức/final” khi còn `[CẦN XÁC MINH]` hoặc chưa có người duyệt.

## Constraints
- Ràng buộc dự án (AGENTS): local-only mặc định; không dependency mới ngoài faster-whisper+python-docx nếu chưa duyệt; không upload; không commit dữ liệu thật.
- Đã được duyệt trong cuộc trao đổi này: thêm dependency web `fastapi` + `uvicorn`; hướng B1 (AI local qua Ollama). Cài đặt Ollama/model là thao tác của người dùng (runtime ngoài, không phải pip dependency của repo).
- Pipeline lõi giữ nguyên: `ffmpeg` + `faster-whisper` (`large-v3`, mặc định `--cpu-threads 4`) + `python-docx`.
- Bản ghi gốc/transcript raw là bất biến; mọi chỉnh sửa lưu file riêng (lớp Processing).
- Nhãn đầu ra: `BẢN NHÁP / ĐÃ RÀ SOÁT / ...` theo `docs/output_quality_gate.md`; `--allow-incomplete`/xuất từ app = draft.

## Approaches considered

| Hướng | Mô tả | Đánh giá |
|---|---|---|
| **A. Web local + form rà soát (chọn)** | App web chạy `localhost` (FastAPI + HTML đơn giản), mở trình duyệt. Bước 3 gọi Ollama local để điền nháp form, người dùng sửa/chốt. | Gọn, cross-platform, UI đủ cho nghe/sửa/xuất; khớp self-install GitHub. Cần 2 dep web nhỏ (đã duyệt). |
| B. GUI desktop (Tkinter) | Cửa sổ native Python stdlib. | Không thêm dep nhưng khó làm màn rà soát transcript/form tốt; UX kém cho người không kỹ thuật. |
| C. Cloud AI / SaaS | Dùng Gemini/ChatGPT theo quy trình mẫu doanh nghiệp gửi. | Trái ràng buộc dữ liệu nội bộ; chỉ được nếu có xác nhận gửi dữ liệu ra ngoài (không chọn). |

Chọn **A + B1** (web local, AI qua Ollama local). Lý do: đáp ứng “họ tự thao tác”, giữ dữ liệu local, tận dụng pipeline hiện có.

## Design (decided)

### Luồng người dùng (4 bước)
```text
[B1] Chọn audio (.m4a/.wav/...) + xem cảnh báo dung lượng/bitrate
  -> [B2] Tạo transcript (faster-whisper local, hiện tiến độ; lưu raw .json/.txt)
  -> [B3] Rà soát transcript: xem theo mốc giờ, sửa chữ, gán người nói (chọn từ roster/nhập),
          đánh dấu [CẦN XÁC MINH]/nghi ảo giác; lưu bản reviewed transcript (file riêng)
  -> [B3] "AI tóm tắt nháp": gửi transcript đã rà soát tới Ollama local -> điền form cấu trúc
  -> [B4] Form biên bản (thành phần, thời gian/địa điểm, nội dung, kết luận/nhiệm vụ,
          biểu quyết theo tên, chữ ký, trích yếu...) + danh sách cảnh báo còn thiếu
  -> Xuất .docx trạng thái BẢN NHÁP
```

### Thành phần kỹ thuật
- **Backend local:** FastAPI + uvicorn phục vụ UI và gọi pipeline Python hiện có (`bienban/*`, `scripts/*`).
- **STT:** `faster-whisper` model `large-v3`, `cpu/int8` mặc định, `cpu_threads=4` (đã kiểm chứng). Ghi `*.raw.json` + `*.raw.txt`.
- **AI bước 3:** gọi Ollama HTTP API local (`http://localhost:11434`) với prompt có schema/ràng buộc (tái dùng `docs/prompt_stage3_extract.md`); output chỉ là nháp để điền form, phải qua rà soát. **Cho phép chế độ “không AI”**: nếu chưa cài Ollama/model, người dùng vẫn dùng được bước 1-2-4 và điền form thủ công.
- **DOCX:** tái dùng `bienban/docx_writer.py` + template/mẫu nội bộ; mở rộng schema để đủ trường Điều 158 trước khi coi là hoàn chỉnh.
- **Lưu trữ:** thư mục làm việc local (`transcripts/`, `output/`) đã gitignore; không DB.

### Kiểm tra điều kiện chạy (startup/check screen)
- Kiểm tra: Python env, ffmpeg có trong PATH, Ollama đang chạy, model STT có sẵn/tải được, model Ollama đã pull.
- Báo thiếu gì + lệnh cài tương ứng (Windows/macOS). Nếu thiếu Ollama/model AI: app vẫn chạy được ở **chế độ không AI** (ẩn/khóa nút “AI tóm tắt”, cho điền form thủ công).

### Quy tắc an toàn trong app
- Mặc định speaker = “Không xác định”; người dùng tự gán.
- Không suy diễn quyết định/biểu quyết; trường thiếu => `[CẦN XÁC MINH]` và cảnh báo.
- Nút xuất chỉ tạo `*_draft.docx` (watermark/nhãn BẢN NHÁP theo quality gate).
- Hiển thị cảnh báo dữ liệu nội bộ: “Xử lý local, không tải lên mạng”.

## Distribution / Install (lý thuyết)
- GitHub repo + README (Windows/macOS). Người dùng có thể đưa link repo cho OpenCode để thực hiện theo README.
- Cài 1 lần: Python 3.11+, ffmpeg, Ollama, lấy mã nguồn, `pip install -r requirements.txt`, tải model STT (~3.1 GB), `ollama pull <model>` (vài GB). ~7–9 bước, cần mạng lúc cài.
- Dùng lại: mở app → chọn file → xử lý/rà soát → xuất (3–4 thao tác). STT 2 giờ có thể mất ~2–4 giờ tùy máy.

## Open questions / left to the builder
- Chọn model Ollama mặc định cho tiếng Việt/tóm tắt (cân bằng RAM/CPU/chất lượng); ghi rõ trong README.
- Cơ chế cài dependency: `requirements.txt`/`pyproject` + hướng dẫn `.venv` cho Windows/macOS.
- Thiết kế màn rà soát transcript (audio playback theo segment hay chỉ mốc giờ + mở file ngoài) — bản đầu chọn cách đơn giản nhất hoạt động tin cậy.
- Mở rộng `bienban/schema.py`/serialization/validation/docx cho đủ trường Điều 158 (vắng/ủy quyền/quorum/phiếu biểu quyết theo tên/chữ ký/lưu trữ/ngôn ngữ).
- Kiểm thử end-to-end trên Windows + macOS; xử lý đường dẫn/ffmpeg discovery khác nhau.
