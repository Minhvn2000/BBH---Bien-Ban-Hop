# Ma trận yêu cầu biên bản HĐQT → trường dữ liệu → trạng thái

> Dùng để trả lời một câu duy nhất: *mỗi yêu cầu pháp luật đã có trường dữ liệu tương ứng chưa, lấy từ đâu, và đang thiếu gì?*
> Căn cứ: Điều 157 và Điều 158 Luật Doanh nghiệp 2020 (đối chiếu VBHN 67/VBHN-VPQH 15/08/2025).
> Trạng thái pháp lý: **Điều 157 — Verified 13/12/2026** (đối chiếu khoản 8–12, VBHN 67/VBHN-VPQH 15/08/2025); **Điều 158 — Claimed** (khoản 2/4/5 chưa đối chiếu nguyên văn). Chi tiết tại `docs/Nghich_dinh_30_spec.md`.

## 1. Cột "schema hiện tại"

Đánh giá trên `bienban/schema.py::MeetingDocument` tại phiên rà soát 13/12/2026:

| Nhãn | Nghĩa |
|---|---|
| `ĐÃ CÓ` | Đã có trường tương ứng trong `MeetingDocument` |
| `MỘT PHẦN` | Có trường gần nghĩa nhưng thiếu chi tiết luật yêu cầu |
| `THIẾU` | Chưa có trường |
| `NGOÀI SCHEMA` | Thuộc lớp kiểm tra pháp lý, không nên là trường văn bản |

## 2. Nhóm A — Điều 158: nội dung biên bản

| Mã | Yêu cầu | Trường đề xuất | Schema hiện tại | Nguồn thực tế |
|---|---|---|---|---|
| `ART158_ID` | Tên, địa chỉ trụ sở, mã số doanh nghiệp | `company.name`, `company.address`, `enterprise_id` | `MỘT PHẦN` (`company_name` có; thiếu `address`, `enterprise_id`) | document/manual |
| `ART158_TIME_PLACE` | Thời gian, địa điểm họp | `meeting.date`, `start_time`, `time_end`, `location` | `MỘT PHẦN` (thiếu `time_end`) | transcript/document |
| `ART158_PURPOSE_AGENDA` | Mục đích, chương trình, nội dung họp | `purpose`, `agenda[]` | `THIẾU` | document/manual |
| `ART158_ATTENDEES` | Từng thành viên dự họp / người được ủy quyền, **cách thức dự họp**; thành viên không dự + **lý do** | `participants[]` + `attendance_method` + `absent_members[]` | `MỘT PHẦN` (`attendees` có tên/chức danh; thiếu cách thức, thiếu danh sách vắng + lý do) | roster/document |
| `ART158_ISSUES` | Vấn đề thảo luận và biểu quyết | `discussion[].topic` / `sections[].heading` | `ĐÃ CÓ` (`sections`) | transcript |
| `ART158_OPINIONS` | Tóm tắt ý kiến **từng thành viên theo trình tự diễn biến** | `member_opinions[]` (`speaker`, `summary`, `evidence`) | `THIẾU` (chỉ có `sections` dạng đoạn văn, không gắn từng người) | transcript |
| `ART158_VOTES` | Kết quả biểu quyết nêu rõ **thành viên** tán thành / không tán thành / không có ý kiến | `vote_items[].members_for[]/members_against[]/members_abstain[]` (+ `evidence[]`); `votes_for/against/abstain` chỉ là số dẫn xuất | `THIẾU` | document (phiếu/biên bản kiểm phiếu); **không** suy từ audio |
| `ART158_RESOLUTIONS` | Vấn đề đã thông qua + **tỷ lệ tương ứng** | `resolutions[]` (`content`, `ratio`, `evidence`) | `MỘT PHẦN` (`conclusions` có nội dung + timestamp; thiếu tỷ lệ, thiếu liên kết biểu quyết) | transcript/document |
| `ART158_SIGNS` | Họ tên, chữ ký chủ tọa và người ghi biên bản | `chair`, `secretary`, `chair_signature_status`, `minute_taker_signature_status` (+ trạng thái ký) | `MỘT PHẦN` (có `chair`/`secretary`; thiếu trạng thái ký/ngoại lệ) | roster/document |
| `ART158_SIGNS_EXCEPTION` | Ngoại lệ khi chủ tọa/người ghi biên bản từ chối ký | `signature_exception_detected` + `requires_manual_review` | `THIẾU` | document/manual — **chỉ kiểm tra thủ công, không tự động** |
| `ART158_RETENTION` | Biên bản + tài liệu họp lưu tại trụ sở chính | `retention_location` | `THIẾU` | document/manual |
| `ART158_LANGUAGE` | Song ngữ: hai bản hiệu lực như nhau, khác biệt thì bản tiếng Việt áp dụng | `document_languages[]`, `prevailing_language` | `THIẾU` | document/manual |

> Ghi chú `ART158_VOTES`: **danh sách tên là dữ liệu gốc**; `votes_for/against/abstain` chỉ được tính dẫn xuất. Không suy tên thành viên từ nhận dạng giọng nói; phải lấy từ phiếu biểu quyết/biên bản kiểm phiếu hoặc nguồn xác nhận.

## 3. Nhóm B — Điều 157: điều kiện họp và thông qua

| Mã | Yêu cầu | Trường đề xuất | Schema hiện tại | Nguồn thực tế |
|---|---|---|---|---|
| `ART157_QUORUM_1` | ≥ 3/4 tổng số thành viên HĐQT dự họp (lần 1) | `total_board_members`, `attending_board_members`, `quorum_requirement` | `THIẾU` | document |
| `ART157_RECONVENE` | Triệu tập lần 2 trong 07 ngày (trừ Điều lệ khác ngắn hơn) | `meeting_call_number`, `first_call_date`, `second_call_date`, `second_call_deadline` | `THIẾU` | document |
| `ART157_QUORUM_2` | > 1/2 tổng số thành viên dự họp (lần 2) | `quorum_requirement` | `THIẾU` | document |
| `ART157_ATTEND_METHOD` | 5 hình thức tham dự được công nhận | `participants[].attendance_method` | `THIẾU` | document |
| `ART157_BALLOT_MAIL` | Phiếu qua thư: phong bì kín, đến Chủ tịch ≥ 1 giờ trước khai mạc | `ballot_delivery_notes` (ghi chú) | `THIẾU` | document |
| `ART157_AUTH` | Ủy quyền phải được đa số thành viên HĐQT chấp thuận | `authorization_approval` | `THIẾU` | document |
| `ART157_VOTE_THRESHOLD` | Đa số thành viên **dự họp** tán thành; Điều lệ có thể cao hơn | `voting_denominator`, `charter_voting_threshold` | `THIẾU` | document |
| `ART157_TIE_BREAK` | Phiếu ngang nhau → theo ý kiến Chủ tịch HĐQT | `tie_break_applied` (bool + ghi chú) | `THIẾU` | document/transcript |

## 4. Nhóm C — Truy vết & trạng thái (không thuộc Điều 157/158 nhưng bắt buộc nội bộ)

| Yêu cầu | Trường đề xuất | Schema hiện tại |
|---|---|---|
| Mỗi mục quan trọng có nguồn | `evidence` chung: `source_type`, `start/end`, `speaker`, `quote` | `MỘT PHẦN` (`timestamp` dạng chuỗi ở `ConclusionItem`, `TaskRow`) |
| Trạng thái xác minh từng giá trị | `verification_status` | `THIẾU` |
| Trạng thái văn bản | `document_status` | `THIẾU` |
| Nhiệm vụ có người/thời hạn/căn cứ | `TaskRow.task/assignee/deadline/basis/timestamp` | `ĐÃ CÓ` |
| Cảnh báo thiếu | `needs_verification[]` | `ĐÃ CÓ` |

## 5. Tổng hợp khoảng trống

**Có thể lấy từ audio (transcript):**
- Diễn biến thảo luận, ý kiến từng người (nếu nhận diện được người nói — hiện chưa có diarization).
- Các câu được nêu rõ là kết luận/quyết định.
- Giờ bắt đầu/kết thúc (tương đối so với file audio, không phải giờ thực).

**Không thể lấy từ audio (bắt buộc tài liệu/nhập tay):**
- Tên/địa chỉ/MST doanh nghiệp, số biên bản.
- Tổng số thành viên HĐQT, số lần triệu tập, ngày triệu tập.
- Danh sách vắng mặt + lý do, văn bản ủy quyền + chấp thuận.
- Điều lệ công ty, tỷ lệ thông qua áp dụng.
- Kết quả biểu quyết theo tên, biên bản kiểm phiếu.
- Chữ ký.

**Chưa có bất kỳ trường nào cho:** `member_opinions`, `vote_items` với `members_for/members_against/members_abstain` + `evidence[]`, `resolutions` có tỷ lệ, `total_board_members`, `meeting_call_number`, `second_call_deadline`, `attendance_method`, `authorization_approval`, `charter_voting_threshold`, `voting_denominator`, `chair_signature_status`/`minute_taker_signature_status`, `signature_exception_detected`, `retention_location`, `document_languages`/`prevailing_language`, `document_status`.

## 6. Thứ tự triển khai đề xuất (khi được duyệt sửa code)

1. Thêm `document_status` + cổng chất lượng (rẻ, chặn rủi ro lớn nhất).
2. Thêm `Evidence` dùng chung + `verification_status` (nền cho mọi thứ khác).
3. Thêm nhóm Điều 158 còn thiếu (`purpose`, `agenda`, `participants` mở rộng, `absent_members`, `member_opinions`, `vote_items`, `resolutions`).
4. Thêm nhóm Điều 157 (`MeetingEvidenceChecker` độc lập, chỉ đọc; **không** kết luận toàn bộ cuộc họp hợp lệ — khoản 3–7, Điều lệ, thẩm quyền triệu tập vẫn do người rà soát).
5. Chỉnh `docx_writer` theo mẫu đơn vị — **sau cùng**, khi có mẫu thật.

Không bước nào được thực hiện trước khi chủ dự án duyệt.
