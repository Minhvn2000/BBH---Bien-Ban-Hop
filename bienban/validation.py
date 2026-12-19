"""Kiểm tra biên bản trước khi bàn giao: thiếu gì, mục nào mất truy vết.

Trả về danh sách lỗi/cảnh báo bằng tiếng Việt (rỗng = đạt).
"""

from __future__ import annotations

from .roster import Roster
from .schema import Attendee, MeetingDocument


def _attendee_check(attendee: Attendee | None, label: str, roster: Roster | None) -> list[str]:
    if attendee is None:
        return [f"thiếu {label}"]
    if roster is not None and roster.resolve_speaker(attendee.name) is None:
        return [f"{label} '{attendee.name}' không có trong danh sách tham dự chính thức"]
    return []


def validate_meeting_document(document: MeetingDocument, roster: Roster | None = None) -> list[str]:
    """Rà soát cấu trúc, truy vết và đối chiếu roster."""
    errors: list[str] = []

    if not document.doc_number.strip():
        errors.append("thiếu số, ký hiệu văn bản")
    if not document.company_name.strip():
        errors.append("thiếu tên cơ quan, tổ chức")
    if not document.meeting_date.strip():
        errors.append("thiếu ngày họp")
    if document.total_members is not None and document.total_members <= 0:
        errors.append("tổng số thành viên HĐQT phải lớn hơn 0")

    errors.extend(_attendee_check(document.chair, "chủ trì", roster))
    errors.extend(_attendee_check(document.secretary, "thư ký", roster))

    if not document.attendees:
        errors.append("thiếu thành phần tham dự")
    for attendee in document.attendees:
        if roster is not None and roster.resolve_speaker(attendee.name) is None:
            errors.append(f"thành viên '{attendee.name}' không có trong danh sách tham dự chính thức")

    if not document.sections:
        errors.append("thiếu nội dung thảo luận")

    for index, conclusion in enumerate(document.conclusions, start=1):
        if not conclusion.content.strip():
            errors.append(f"kết luận {index} không có nội dung")
        if not conclusion.timestamp.strip():
            errors.append(f"kết luận {index} thiếu timestamp truy vết")

    for index, task in enumerate(document.tasks, start=1):
        if not task.task.strip():
            errors.append(f"nhiệm vụ {index} không có nội dung")
        if not (task.assignee or "").strip():
            errors.append(f"nhiệm vụ {index} thiếu người phụ trách")
        if not (task.deadline or "").strip():
            errors.append(f"nhiệm vụ {index} thiếu thời hạn")
        if not (task.basis or "").strip():
            errors.append(f"nhiệm vụ {index} thiếu căn cứ thực hiện")
        if not task.timestamp.strip():
            errors.append(f"nhiệm vụ {index} thiếu timestamp truy vết")

    for index, member in enumerate(document.absent_members, start=1):
        if not member.name.strip():
            errors.append(f"thành viên vắng {index} thiếu tên")
        if not member.reason.strip():
            errors.append(f"thành viên vắng '{member.name or index}' thiếu lý do")
        if member.authorized_to.strip() and not member.authorization_note.strip():
            errors.append(f"ủy quyền của '{member.name or index}' thiếu căn cứ/chấp thuận")

    for index, vote in enumerate(document.votes, start=1):
        label = vote.title.strip() or f"#{index}"
        if not vote.title.strip():
            errors.append(f"biểu quyết {index} thiếu tiêu đề/nội dung")
        has_names = bool(vote.members_for or vote.members_against or vote.members_abstain)
        has_counts = any(v is not None for v in (vote.approved_count, vote.rejected_count, vote.abstain_count))
        if not has_names and not has_counts:
            errors.append(f"biểu quyết '{label}' thiếu dữ liệu (cần danh sách tên hoặc số phiếu có căn cứ)")
        if vote.approved_count is not None and vote.approved_count != len(vote.members_for) and vote.members_for:
            errors.append(f"biểu quyết '{label}': số tán thành không khớp danh sách tên")
        if vote.rejected_count is not None and vote.rejected_count != len(vote.members_against) and vote.members_against:
            errors.append(f"biểu quyết '{label}': số không tán thành không khớp danh sách tên")
        if vote.abstain_count is not None and vote.abstain_count != len(vote.members_abstain) and vote.members_abstain:
            errors.append(f"biểu quyết '{label}': số không ý kiến không khớp danh sách tên")
        if has_names and not vote.evidence:
            errors.append(f"biểu quyết '{label}' thiếu bằng chứng (phiếu/biên bản kiểm phiếu/nguồn xác nhận)")

    if document.signature_refusal_note.strip():
        errors.append("có ghi nhận từ chối ký: cần kiểm tra thủ công (Điều 158 khoản 2), không tự kết luận hiệu lực")

    if document.status not in {"draft", "reviewed", "final"}:
        errors.append("trạng thái biên bản không hợp lệ (chỉ draft/reviewed/final)")
    if document.status in {"reviewed", "final"}:
        if document.needs_verification:
            errors.append("biên bản reviewed/final không được còn mục [CẦN XÁC MINH]")
        if not document.reviewer.strip():
            errors.append("biên bản reviewed/final thiếu người rà soát/phê duyệt")
        if not document.reviewed_at.strip():
            errors.append("biên bản reviewed/final thiếu thời điểm rà soát/phê duyệt")
    if document.status == "final" and "[CẦN XÁC MINH" in " ".join(errors):
        # already covered by needs_verification, but keep explicit guard
        pass

    return errors
