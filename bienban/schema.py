"""Schema co ban cho cac stage: transcript, ket qua trich xuat, bien ban."""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Optional


@dataclass(frozen=True)
class TranscriptSegment:
    """Mot doan transcript gom nguyen van + timestamp truy xuat."""

    start_seconds: float
    end_seconds: float
    text: str
    speaker: Optional[str] = None

    @property
    def start_hms(self) -> str:
        from .timecode import format_hms_ms

        return format_hms_ms(self.start_seconds)

    @property
    def end_hms(self) -> str:
        from .timecode import format_hms_ms

        return format_hms_ms(self.end_seconds)


@dataclass(frozen=True)
class DecisionItem:
    """Ket luan / quyet dich tu transcript (co gia thuyet nhan duoc)."""

    content: str
    evidence_seconds: float
    owner: Optional[str] = None
    deadline: Optional[str] = None


@dataclass(frozen=True)
class TaskItem:
    """Nhiem vu phan cong."""

    task: str
    assignee: Optional[str]
    deadline: Optional[str]
    evidence_seconds: float


@dataclass(frozen=True)
class ExtractedInfo:
    """Ket qua Stage 3 - tong hop cac thong tin duoc trich xuat."""

    attendees: list[str] = field(default_factory=list)
    chair: Optional[str] = None
    secretary: Optional[str] = None
    discussion_summary: str = ""
    decisions: list[DecisionItem] = field(default_factory=list)
    tasks: list[TaskItem] = field(default_factory=list)
    needs_verification: list[str] = field(default_factory=list)
    evidence_seconds: dict[str, float] = field(default_factory=dict)


@dataclass(frozen=True)
class BienBanDocx:
    """Ket qua Stage 4 - du lieu dua vao template DOCX."""

    title: str = ""
    organization: str = ""
    meeting_date: str = ""
    meeting_place: str = ""
    chair: str = ""
    secretary: str = ""
    attendees: list[str] = field(default_factory=list)
    discussion_summary: str = ""
    decisions: list[str] = field(default_factory=list)
    tasks: list[str] = field(default_factory=list)
    closing_note: str = ""


def require_nonnegative(seconds: float, field_name: str = "seconds") -> None:
    if seconds < 0:
        raise ValueError(f"{field_name} must be non-negative, got {seconds}")


# --------------------------------------------------------------------------
# Stage 4 — mô hình biên bản hoàn chỉnh
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Attendee:
    """Một người tham dự, kèm chức danh và vai trò trong cuộc họp."""

    name: str
    title: str = ""
    role_note: str = ""
    attendance_mode: str = ""  # trực tiếp / trực tuyến / ủy quyền / khác (nếu có)


@dataclass(frozen=True)
class Section:
    """Một mục nội dung thảo luận."""

    heading: str
    paragraphs: tuple[str, ...] = ()


@dataclass(frozen=True)
class ConclusionItem:
    """Kết luận/quyết định kèm mốc thời gian truy vết."""

    content: str
    timestamp: str = ""


@dataclass(frozen=True)
class TaskRow:
    """Một dòng trong bảng phân công nhiệm vụ."""

    task: str
    assignee: str | None = None
    deadline: str | None = None
    basis: str | None = None
    timestamp: str = ""


@dataclass(frozen=True)
class AbsentMember:
    """Thành viên vắng mặt / không tham dự (chỉ ghi khi có dữ liệu)."""

    name: str
    title: str = ""
    reason: str = ""
    authorized_to: str = ""  # tên người được ủy quyền (nếu có)
    authorization_note: str = ""  # căn cứ/chấp thuận ủy quyền (nếu có)


@dataclass(frozen=True)
class VoteRecord:
    """Kết quả biểu quyết theo tên (Điều 158). Số phiếu chỉ là dẫn xuất."""

    title: str
    members_for: tuple[str, ...] = ()
    members_against: tuple[str, ...] = ()
    members_abstain: tuple[str, ...] = ()
    passed: bool | None = None
    approved_count: int | None = None
    rejected_count: int | None = None
    abstain_count: int | None = None
    approval_ratio: str = ""  # tỷ lệ nếu có (vd 3/4)
    evidence: tuple[str, ...] = ()
    note: str = ""


@dataclass(frozen=True)
class MeetingDocument:
    """Toàn bộ dữ liệu để dựng file DOCX biên bản."""

    company_name: str = ""
    unit_name: str = "HỘI ĐỒNG QUẢN TRỊ"
    doc_number: str = ""
    location: str = ""
    meeting_date: str = ""
    start_time: str = ""
    end_time: str = ""
    chair: Attendee | None = None
    secretary: Attendee | None = None
    attendees: tuple[Attendee, ...] = ()
    sections: tuple[Section, ...] = ()
    conclusions: tuple[ConclusionItem, ...] = ()
    tasks: tuple[TaskRow, ...] = ()
    needs_verification: tuple[str, ...] = ()
    # Điều 158 / bằng chứng (chỉ lưu khi có dữ liệu)
    total_members: int | None = None
    meeting_call: str = ""  # lần 1 / lần 2 (nếu có)
    second_call_deadline: str = ""  # chỉ dùng khi liên quan triệu tập lần 2
    attendance_mode: str = ""
    absent_members: tuple[AbsentMember, ...] = ()
    votes: tuple[VoteRecord, ...] = ()
    retention_location: str = ""
    bilingual_note: str = ""
    signature_refusal_note: str = ""
    # metadata trạng thái (hệ thống không tự gán final)
    status: str = "draft"
    reviewer: str = ""
    reviewed_at: str = ""

    def with_tasks(self, tasks: list[TaskRow]) -> "MeetingDocument":
        return replace(self, tasks=tuple(tasks))
