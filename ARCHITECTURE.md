# Kiến trúc & quy ước dự án

Tài liệu nghiệp vụ cốt lõi nằm ở `AGENTS.md`. File này chỉ ghi quy ước kỹ thuật.

## Cấu trúc

| Đường dẫn | Vai trò |
|-----------|---------|
| `bienban/timecode.py` | `HH:MM:SS[.mmm]` ⇄ giây; round-trip |
| `bienban/schema.py` | Dataclass cho 4 stage, bất biến (`frozen=True`) |
| `bienban/roster.py` | Danh sách 4 thành viên HĐQT + đối chiếu người nói (bỏ dấu) |
| `bienban/transcript.py` | Render/parse transcript có timestamp (đầu vào prompt Stage 3) |
| `bienban/audio.py` | Lập kế hoạch chia đoạn audio có overlap |
| `bienban/format.py` | Hằng số định dạng (tham chiếu NĐ30) + `validate_format()` |
| `bienban/media.py` | ffprobe/ffmpeg wrapper (Stage 1) |
| `bienban/docx_writer.py` | Dựng DOCX (Stage 4) |
| `bienban/serialization.py` | JSON ↔ MeetingDocument |
| `bienban/validation.py` | Kiểm tra **cấu trúc/truy vết/roster** trước xuất (chưa phải kiểm tra pháp lý) |
| `docs/` | Spec pháp lý/thể thức, ma trận yêu cầu, cổng chất lượng, prompt Stage 3, research, quy tắc biên tập |
| `tests/` | unittest, chuẩn TDD |

## Lệnh

```powershell
# Chạy toàn bộ test (từ thư mục gốc)
.\.venv\Scripts\python.exe -m unittest discover -s tests -t . -v

# Chạy một file
.\.venv\Scripts\python.exe -m unittest tests.test_roster -v
```

**Trạng thái test (đã chạy lại 13/12/2026):** `Ran 106 tests in 0.408s` → `OK`, exit code 0.

### Dependency thực tế

| Phạm vi | Dependency |
|---|---|
| `bienban/` (trừ `docx_writer.py`) | Chỉ thư viện chuẩn Python |
| `bienban/docx_writer.py` | `python-docx` 1.2.0 |
| `scripts/transcribe.py` | `faster-whisper` 1.2.1 + `ffmpeg`/`ffprobe` trong PATH |
| `scripts/build_docx.py` | `python-docx` |

Không cài thêm gói nào ngoài hai gói đã được duyệt. `.venv` là môi trường duy nhất được dùng.

## Bất biến dữ liệu (invariants)

1. Transcript gốc chỉ ghi một lần, không sửa. Bản sửa là file khác.
2. Mọi mục kết luận/nhiệm vụ phải có `evidence_seconds` trỏ về mốc thời gian. **Mở rộng khi có schema HĐQT**: vấn đề biểu quyết, tỷ lệ thông qua, ủy quyền/vắng mặt cũng phải có nguồn (`transcript timestamp` hoặc `doc/manual`).
3. Mọi thông tin thiếu → `[CẦN XÁC MINH: ...]`, không điền suy đoán. Không suy đoán biểu quyết/tỷ lệ/số phiếu.
4. Không nhãn người nói nào ra khỏi pipeline mà chưa đối chiếu roster.
5. Phân biệt 3 loại: biên bản chung / biên bản HĐQT (Điều 157 + 158 Luật DN) / văn bản hành chính (NĐ30). Chưa chốt loại hình tổ chức thì không claim tuân thủ.
6. Hệ thống **không** tự tuyên bố cuộc họp/nghị quyết hợp lệ; không tự gán trạng thái `final`.
7. Ba lớp dữ liệu Raw → Processing → Output tách biệt; không ghi đè lớp trước.
8. Biểu quyết lưu **theo tên thành viên** (`members_for/against/abstain` + `evidence[]`); số phiếu chỉ là dẫn xuất; không suy tên từ nhận dạng giọng nói.
9. Ngoại lệ chữ ký (Điều 158 khoản 2) **không được tự động hóa** — chỉ nhận diện và chuyển kiểm tra thủ công. Biên bản song ngữ: hai bản hiệu lực như nhau, khác biệt thì bản tiếng Việt áp dụng.

## Ba lớp dữ liệu

| Lớp | Vị trí (quy ước) | Được phép sửa | Ghi chú |
|---|---|---|---|
| **Raw** | `testduan.m4a`, `transcripts/*.raw.json`, `transcripts/*.raw.txt` | Không | Write-once; mọi bản khác phải là file mới |
| **Processing** | `transcripts_edited/`, `output/*.json` | Có, có kiểm soát | Phải giữ liên kết timestamp/evidence về Raw |
| **Output** | `output/*_draft.docx`, `*_reviewed.docx`, `*_final.docx`, báo cáo rà soát | Chỉ bằng cách sinh lại | Trạng thái ghi trong metadata/JSON, không sửa tay nhãn |

Chi tiết cổng chất lượng: `docs/output_quality_gate.md`.

## Thành phần thiết kế chưa triển khai (khái niệm)

| Thành phần | Vai trò | Trạng thái |
|---|---|---|
| `MeetingEvidenceChecker` | Đối chiếu **dữ liệu có/thiếu** và phép tính tỷ lệ theo Điều 157 khoản 8–12 trên dữ liệu đã khai báo; **không** kết luận toàn bộ cuộc họp hợp lệ; luôn trả `requires_human_legal_review = true` | Chưa code — đặc tả tại `docs/Nghich_dinh_30_spec.md` mục 5 |
| `OutputQualityGate` | Cổng `draft → reviewed → final`, không cho nhảy cấp | Chưa code — đặc tả tại `docs/output_quality_gate.md` |
| `Evidence` dùng chung | `source_type`, `start/end`, `speaker`, `quote`, `verification_status` | Chưa code — ma trận tại `docs/board_minutes_requirements.md` |

`bienban/validation.py` hiện chỉ kiểm tra cấu trúc; **không** thay thế hai lớp trên.

## Chưa có (chờ mẫu/quyết định)

- Mẫu DOCX HĐQT đã phê duyệt + thông tin công ty (tên/địa chỉ/MST/số biên bản).
- Mở rộng `schema`/DOCX cho trường HĐQT Điều 158 (mục đích/chương trình, cách thức dự họp, vắng mặt + lý do, ý kiến từng thành viên, biểu quyết theo tên, tỷ lệ, chữ ký).
- Trường Điều 157 (`total_board_members`, `meeting_call_number`, `first_call_date`, `second_call_date`, `second_call_deadline`, `quorum_requirement`, `authorization_approval`, `charter_voting_threshold`, `voting_denominator`) — nguồn tài liệu/nhập tay.
- Trường Điều 158 bổ sung: `members_for/against/abstain` + `evidence[]`, `signature_exception_detected`, `retention_location`, `document_languages`/`prevailing_language`.
- Gán speaker theo roster (manual) sau khi có transcript.
- Chạy STT full 2 giờ local (cần xác nhận quyền xử lý).
- CLI điều phối end-to-end.
