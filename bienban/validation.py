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

    return errors
