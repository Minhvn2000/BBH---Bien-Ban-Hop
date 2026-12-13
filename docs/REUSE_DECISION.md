# Quyết định tái sử dụng (Reuse Decision)

Ngày: 2026-12-12. Cập nhật 2026-12-13: bổ sung Điều 158 khoản 2/4/5, biểu quyết theo tên thành viên, đổi tên `MeetingEvidenceChecker`. Căn cứ: `docs/RESEARCH_EXISTING_SOLUTIONS.md`, `docs/REPOSITORY_TECHNICAL_REVIEW.md`, `AGENTS.md`, trạng thái workspace hiện tại.

## Bối cảnh ràng buộc

- Dữ liệu: cuộc họp HĐQT nội bộ, **mặc định local-only**, không upload khi chưa có phép rõ ràng.
- Môi trường đích (đã nêu): Windows 10, Ryzen 5 3600, AMD RX 6600 XT 8GB, RAM 16GB DDR4. (Máy dev hiện có 32GB nhưng không được xem là điều kiện tối thiểu.)
- Đầu ra: biên bản cuộc họp HĐQT `.docx` có truy vết timestamp, không bịa.
- **Pháp lý chưa chốt**: NĐ30/2020 Điều 2 khoản 1 áp dụng trực tiếp với cơ quan/tổ chức nhà nước và DNNN; khoản 2 chỉ liệt kê tổ chức chính trị, chính trị - xã hội, xã hội, xã hội - nghề nghiệp (danh sách đóng, **không** có "tổ chức kinh tế"). Biên bản HĐQT công ty (nếu thuộc Luật DN) phải đối chiếu **Điều 157 + Điều 158 Luật Doanh nghiệp 2020** (và VB hợp nhất 67/VBHN-VPQH 15/08/2025). Chưa xác nhận loại hình tổ chức => chưa claim tuân thủ.
- Nguồn: file `testduan.m4a` ~2h01m, mono 48kHz AAC 68kbps (bitrate thấp).

## Các phương án

| Phương án | Đánh giá | Kết luận |
|---|---|---|
| A. Dùng app có sẵn nguyên trạng | Không app nào chứng minh đủ: NĐ30 + local + DOCX đúng mẫu + roster/truy vết bắt buộc. Nominute mạnh về UX nhưng cloud (Singapore), không chứng minh NĐ30. NoteX Enterprise hứa self-host/mẫu riêng nhưng chưa xác minh bằng demo/hợp đồng. | **Không chọn** |
| B. Cấu hình app có sẵn + template | Chỉ khả thi nếu NoteX Enterprise (hoặc tương đương) được xác nhận self-host/on-prem VN, export DOCX theo mẫu NĐ30, và đơn vị chấp thuận dùng sản phẩm. Hiện chưa có bằng chứng đủ. | **Phương án dự phòng** (cần vendor demo + xác nhận pháp lý/dữ liệu) |
| C. Mở rộng app open-source có sẵn | MICO360 bị loại (Proprietary). `minutes` (MIT) gần nhất nhưng thiếu DOCX NĐ30, thiếu VN-first, phụ thuộc pyannote HF terms; fork sẽ kéo cả stack/UI không cần thiết. `meeting-assistant` quá nặng (Tauri/Rust/workers), target Win11. | **Không chọn làm nền tảng chính** |
| D. Ghép components từ nhiều project | Có thể tái dùng *ý tưởng* (pipeline minutes, citation/provenance) nhưng code license/dependency phức tạp; copy code không được phép khi chưa rà license chi tiết. | **Chỉ tái dùng ý tưởng, không copy code** |
| E. Ứng dụng nhỏ tự viết quanh thư viện có sẵn | Phù hợp nhất: dùng ffmpeg (đã có), faster-whisper (local, MIT, đã cài), python-docx (MIT, đã cài), tự kiểm soát schema NĐ30/validation/roster/provenance. Phần còn thiếu nhỏ và đặc thù VN. | **CHỌN** |
| F. Tự làm từ đầu mọi thứ (kể cả ASR/DOCX engine) | Không cần thiết; ASR/DOCX đã có thư viện tốt. | **Không chọn** |

## Quyết định: **E — Ứng dụng nhỏ tự viết quanh thư viện có sẵn**

### Vì sao
1. **Privacy/local**: faster-whisper + ffmpeg chạy local trên CPU; không cần cloud. Phù hợp dữ liệu HĐQT.
2. **Khoảng trống đặc thù**: NĐ30/roster/provenance/`[CẦN XÁC MINH]` là logic nghiệp vụ nhỏ nhưng bắt buộc — không app nào có sẵn.
3. **Kiểm soát được**: mã nằm trong repo, test được (đã có 106 test pass), không phụ thuộc vendor/license mơ hồ.
4. **Tận dụng có sẵn**: ffmpeg (đã cài), Python 3.11, faster-whisper, python-docx; tái dùng pattern từ `jrwray/minutes` (timestamped segments + summary schema) và `meeting-assistant` (citation/provenance) như *ý tưởng thiết kế*, không copy code.

### Tái dùng cái gì
- **Tái dùng trực tiếp (tool/library)**: `ffmpeg/ffprobe`, `faster-whisper` (ASR local), `python-docx` (DOCX), Python stdlib.
- **Tái dùng ý tưởng** (không copy code): schema transcript có timestamp (minutes/meeting-assistant), tách raw vs edited, action/decision có owner/deadline/evidence, validation trước export.
- **Đã có trong repo**: `bienban/` (timecode, schema, roster, transcript, audio plan, format NĐ30, media probe, docx writer, validation, serialization) + scripts STT/build.

### Phải tự phát triển
- Chuẩn hóa mẫu biên bản HĐQT theo mẫu đơn vị (khi nhận được).
- **Mở rộng schema HĐQT** (khi được duyệt): tên/địa chỉ/MST công ty; mục đích/chương trình; thành phần dự họp/ủy quyền/vắng mặt/lý do/cách thức dự họp; ý kiến từng thành viên theo trình tự; vấn đề biểu quyết; kết quả tán thành/không tán thành/không ý kiến **theo tên**; vấn đề được thông qua và tỷ lệ; chữ ký chủ tọa/người ghi biên bản. Các trường này không suy ra được từ audio.
- **Trường điều kiện họp (Điều 157)**: `total_board_members`, `meeting_call_number`, `first_call_date`, `second_call_deadline`, `attending_board_members`, `quorum_requirement`, `attendance_method`, `authorization_approval`, `charter_voting_threshold`, `voting_denominator` — nguồn tài liệu/nhập tay.
- **Điều 158 khoản 2/4/5**: nhận diện ngoại lệ chữ ký để **chuyển kiểm tra thủ công** (không tự động hóa), ghi nhận nơi lưu trữ tại trụ sở chính, quản lý biên bản song ngữ với bản tiếng Việt ưu tiên.
- **`MeetingEvidenceChecker`** (khái niệm; tên cũ `MeetingValidityValidator` đã bỏ): chỉ nêu dữ liệu có/thiếu + phép tính trên dữ liệu khai báo, **không** chứng nhận hợp lệ pháp lý; khoản 3–7, Điều lệ, thẩm quyền triệu tập vẫn do người rà soát. Đặc tả: `docs/Nghich_dinh_30_spec.md` mục 5.
- **`OutputQualityGate`** (khái niệm): `draft → reviewed → final`, không nhảy cấp. Đặc tả: `docs/output_quality_gate.md`.
- **`Evidence` dùng chung**: `source_type`, `start/end`, `speaker`, `quote`, `verification_status`. Ma trận: `docs/board_minutes_requirements.md`.
- Pipeline điều phối end-to-end (CLI) + xử lý lỗi/thông báo tiếng Việt.
- Gán người nói theo roster (manual mapping/đối chiếu) vì faster-whisper không diarization; hoặc đánh dấu `[CẦN XÁC MINH]`.
- Quy trình biên tập transcript (human-in-the-loop) và điền JSON biên bản.
- Đóng gói chạy 1 lệnh cho người dùng Windows (sau khi chốt).

### Không làm / không mặc định
- Không dùng MICO360 code (Proprietary).
- Không cloud STT/LLM khi chưa có phép.
- Không cài thêm dependency khi chưa duyệt.
- Không claim "đã tuân thủ NĐ30" khi chưa đối chiếu mẫu thật.

## Rủi ro & giảm thiểu

| Rủi ro | Ảnh hưởng | Giảm thiểu |
|---|---|---|
| Audio 68kbps, 2 giờ, có thể nhiễu | STT sai | chạy `medium`/`large-v3` local; chia đoạn; VAD; giữ timestamp để dò lại; human review |
| Không diarization tự động | Không biết ai nói | roster 4 người; đánh dấu speaker unknown; đối chiếu thủ công; nhắc người họp tự xưng tên đầu buổi |
| CPU-only (AMD, không CUDA) | Chậm | chạy nền; chunk; cho phép resume theo đoạn; chấp nhận thời gian |
| Không có mẫu DOCX đơn vị | Sai thể thức | giữ field `[CẦN XÁC MINH]`; tách format constants; chờ mẫu rồi chỉnh |
| "Suy đoán" của LLM khi tóm tắt | Bịa nội dung | Stage 3 bắt buộc trích xuất có evidence + review; không tự điền field thiếu |

## Điều cần phê duyệt từ chủ dự án

1. Xác nhận **chạy STT local toàn bộ 2 giờ** trên máy này (CPU, có thể mất ~1.5–3 giờ với model medium/large-v3). 
2. Cung cấp **mẫu biên bản HĐQT đã phê duyệt** (bản ẩn thông tin nhạy cảm) + thông tin cố định: tên công ty, địa chỉ, MST, số biên bản.
3. Xác nhận **loại hình tổ chức** (CTCP tư nhân/DNNH/khác) để chốt căn cứ pháp lý.
4. Xác nhận có **biểu quyết** không; nếu có cung cấp kết quả biểu quyết/vắng mặt/ủy quyền.
5. Quyết định có dùng LLM local (Ollama) cho Stage 3 hay người biên tập tự tóm tắt từ transcript có timestamp. (Ollama = cài thêm; cần duyệt riêng.)
6. Xác nhận "Voica" là sản phẩm nào (nếu cần đánh giá thêm).

## Độ phức tạp ước lượng (phần còn lại)

- Chạy STT full + rà soát transcript: **vừa** (phụ thuộc chất lượng audio).
- Mapping speaker thủ công theo roster: **nhỏ-vừa** (4 người, 2 giờ).
- Template DOCX đúng mẫu đơn vị: **nhỏ** khi có mẫu.
- CLI gom stage + hướng dẫn vận hành: **nhỏ**.
- Tổng: nhỏ-vừa, không cần xây app lớn.
