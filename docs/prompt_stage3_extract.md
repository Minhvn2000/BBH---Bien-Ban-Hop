# Prompt Stage 3 — Trích xuất thông tin từ transcript (bản nháp)

> Dùng khi có transcript có timestamp. Không chạy LLM cloud khi chưa được phép. Mọi kết quả phải được con người duyệt.
> Đầu ra của bước này **luôn** là `document_status = "draft"`.

## Nguyên tắc

1. Chỉ dùng nội dung có trong transcript/tài liệu đính kèm. Không có → `null` + `"missing"`, hoặc `[CẦN XÁC MINH: ...]`.
2. Phân biệt 5 cấp độ: **phát biểu ý kiến** / **đề xuất** / **kết luận của chủ trì** / **quyết định được thông qua** / **kết quả biểu quyết**. Không nâng cấp đề xuất thành quyết định.
3. Không tự tạo: tên người, chức vụ, MST, địa chỉ, số biên bản, tỷ lệ biểu quyết, số phiếu, số lần triệu tập, deadline, căn cứ pháp lý.
4. Mỗi mục quan trọng phải có `evidence` (timestamp + loại nguồn). Không có evidence → không đưa vào mục "đã thông qua".
5. Giữ transcript gốc bất biến.
6. **Không kết luận pháp lý.** Không ghi "cuộc họp hợp lệ", "nghị quyết hợp lệ", "đúng quy định". Chỉ ghi dữ kiện và điểm cần kiểm tra.

## Đầu vào

- Transcript dạng `[HH:MM:SS.mmm] Người nói: ...`
- (nếu có) roster, chương trình họp, tài liệu biểu quyết, Điều lệ, biên bản kiểm phiếu, giấy ủy quyền.

## Đầu ra JSON (đề xuất, mở rộng cho biên bản HĐQT)

```json
{
  "document_status": "draft",
  "meeting_type": "board_of_directors",
  "company": {
    "name": null,
    "address": null,
    "enterprise_id": null,
    "source_type": "document|manual|missing"
  },
  "meeting": {
    "date": "07/12/2026",
    "time_start": null,
    "time_end": null,
    "location": null,
    "purpose": null,
    "agenda": [],
    "meeting_format": "in_person|online|hybrid|unknown",
    "doc_number": null,
    "source_type": "transcript|document|manual|missing"
  },
  "participants": [
    {
      "name": null,
      "title": null,
      "role": "chair|secretary|member|attendee|unknown",
      "attendance": "present|authorized|absent|unknown",
      "attendance_method": "in_person|authorized_proxy|online|electronic_ballot|mail|fax|email|other|unknown",
      "authorized_for": null,
      "source_type": "roster|transcript|document|unknown",
      "verification_status": "stated|derived|unverified|missing"
    }
  ],
  "absent_members": [
    {"name": null, "reason": null, "source_type": "document|manual|missing"}
  ],
  "discussion": [
    {
      "topic": null,
      "speaker": null,
      "summary": null,
      "type": "opinion|proposal|report|question|answer|chair_conclusion",
      "evidence": {
        "source_type": "transcript",
        "start": "HH:MM:SS.mmm",
        "end": "HH:MM:SS.mmm",
        "quote": null
      },
      "verification_status": "stated|derived|unverified"
    }
  ],
  "member_opinions": [
    {
      "speaker": null,
      "summary": null,
      "sequence_no": 1,
      "evidence": {"source_type": "transcript", "start": null, "end": null, "quote": null},
      "verification_status": "stated|derived|unverified"
    }
  ],
  "votes": [
    {
      "issue": null,
      "members_for": [],
      "members_against": [],
      "members_abstain": [],
      "votes_for": null,
      "votes_against": null,
      "votes_abstain": null,
      "voting_denominator": null,
      "charter_voting_threshold": null,
      "approval_ratio": null,
      "approved": null,
      "evidence": [
        {"source_type": "document|transcript", "start": null, "end": null, "quote": null, "document_ref": null}
      ],
      "status": "stated|derived|needs_verification"
    }
  ],
  "validity": {
    "total_board_members": null,
    "meeting_call_number": null,
    "first_call_date": null,
    "second_call_date": null,
    "second_call_deadline": null,
    "attending_board_members": null,
    "quorum_requirement": null,
    "authorization_approval": null,
    "tie_break_applied": null,
    "source_type": "document|manual|missing",
    "verification_status": "stated|derived|unverified|missing"
  },
  "signatures": {
    "chair_status": "signed|refused|unknown",
    "minute_taker_status": "signed|refused|unknown",
    "signature_exception_detected": null,
    "requires_manual_review": true,
    "source_type": "document|manual|missing"
  },
  "retention_location": null,
  "document_languages": [],
  "prevailing_language": null,
  "decisions": [
    {
      "content": null,
      "approved": null,
      "evidence": {"source_type": "transcript", "start": null, "end": null, "quote": null},
      "status": "stated|needs_verification"
    }
  ],
  "tasks": [
    {
      "task": null,
      "assignee": null,
      "deadline": null,
      "basis": null,
      "evidence": {"source_type": "transcript", "start": null, "end": null, "quote": null},
      "status": "stated|needs_verification"
    }
  ],
  "needs_verification": [],
  "notes": "Mọi trường null/needs_verification phải được người phụ trách điền hoặc xác nhận trước khi chuyển sang reviewed."
}
```

## Quy tắc riêng cho HĐQT

### Điều 158 — nội dung biên bản
- "Tóm tắt phát biểu ý kiến của từng thành viên **theo trình tự diễn biến**" → `member_opinions[]` phải giữ đúng thứ tự thời gian (`sequence_no`) và gắn người nói nếu xác định được.
- "Kết quả biểu quyết ghi rõ thành viên tán thành/không tán thành/không có ý kiến" → `votes[].members_for/members_against/members_abstain` là **danh sách tên**, không phải chỉ số đếm. `votes_for/against/abstain` (số) chỉ là giá trị **dẫn xuất**, không thay thế danh sách tên.
- "Vấn đề đã được thông qua và tỷ lệ tương ứng" → chỉ điền `approval_ratio` khi có cả tử số và mẫu số từ nguồn rõ ràng.
- Danh sách tên biểu quyết chỉ lấy từ **phiếu biểu quyết / biên bản kiểm phiếu / nguồn xác nhận**; **không** suy từ nhận dạng giọng nói. Không có nguồn → danh sách rỗng + `needs_verification`.
- Thành viên vắng/ủy quyền thường không có trong audio → lấy từ tài liệu/nhập tay.

### Điều 158 khoản 2, 4, 5 — ngoại lệ chữ ký, lưu trữ, song ngữ
- `signatures`: chỉ điền từ tài liệu/nhập tay. `signature_exception_detected = true` (chủ tọa/người ghi biên bản từ chối ký) ⇒ **luôn** `requires_manual_review = true`; không tự kết luận biên bản hợp lệ, không tự bỏ trường chữ ký.
- `retention_location`: nơi lưu biên bản + tài liệu họp; luật yêu cầu trụ sở chính. Không suy từ audio.
- `document_languages` / `prevailing_language`: nếu song ngữ, hai bản hiệu lực như nhau; khác biệt thì bản tiếng Việt áp dụng. Không tự dịch.

### Điều 157 — điều kiện họp (không suy ra từ audio)
- `total_board_members`, `meeting_call_number`, `first_call_date`, `second_call_date`, `second_call_deadline`, `authorization_approval`, `charter_voting_threshold` → nguồn `document`/`manual`. Nếu không có tài liệu → `null` + `missing`, **không** đếm số giọng nói để suy ra.
- `second_call_deadline` là trường riêng (07 ngày kể từ ngày dự định họp lần 1, hoặc ngắn hơn theo Điều lệ), không suy từ `meeting_call_number`.
- `attending_board_members` chỉ điền khi có điểm danh; không suy từ số người phát biểu.
- Không tự tính "đủ 3/4" hay "hợp lệ". Việc đối chiếu tỷ lệ thuộc `MeetingEvidenceChecker` (xem `docs/Nghich_dinh_30_spec.md` mục 5); checker cũng **không** kết luận toàn bộ cuộc họp hợp lệ.
- Nếu Điều lệ chưa có → `charter_voting_threshold = null`, không mặc định bằng luật.

### Cấm tuyệt đối
- Điền `members_for/members_against/members_abstain` bằng tên suy đoán; điền `votes_for/against/abstain = 0` hoặc `100%` khi không có dữ liệu.
- Suy tên thành viên biểu quyết từ nhận dạng giọng nói hoặc từ việc ai phát biểu nhiều.
- Viết "đã thông qua" khi chỉ có "mọi người đồng ý nhé" mà không có nêu vấn đề biểu quyết.
- Gán người nói ngoài roster hoặc suy danh tính từ `speaker_1/speaker_2`.
- Tự áp dụng ngoại lệ chữ ký (Điều 158 khoản 2) hoặc tự kết luận biên bản hợp lệ.
- Tự dịch hoặc coi bản dịch là bản chính khi lập song ngữ.
- Đặt `document_status = "final"`.

## Kiểm tra đầu ra

- [ ] Không có trường nào được bịa; trường thiếu đánh `null` + `missing` hoặc `needs_verification`.
- [ ] Mọi `decision`/`task`/`vote` có `evidence` hoặc bị đánh `needs_verification`.
- [ ] Mọi `evidence` có `source_type`.
- [ ] Mỗi `vote` có danh sách `members_for/members_against/members_abstain` (có thể rỗng nếu thiếu nguồn); số phiếu chỉ là dẫn xuất.
- [ ] Nếu `signatures.signature_exception_detected` khác null/true ⇒ `requires_manual_review = true`, không tự kết luận.
- [ ] Người nói không khớp roster → không gán tên, đưa vào `needs_verification`.
- [ ] Không có câu khẳng định pháp lý ("hợp lệ", "đúng luật", "tuân thủ NĐ30").
- [ ] Transcript gốc không bị sửa.
- [ ] `document_status` vẫn là `draft`.
