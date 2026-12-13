"""Danh sách thành phần tham dự chính thức, dùng để đối chiếu người phát biểu.

Quy tắc: chỉ đối chiếu trong danh sách này. Người lạ trong transcript phải được
đánh dấu để xác minh, không tự gán vào một thành viên.
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass, field

_D_STROKE = str.maketrans({"đ": "d", "Đ": "D"})


def normalize_name(name: str) -> str:
    """Chuẩn hóa tên để so khớp: bỏ dấu, lowercase, gộp khoảng trắng."""
    lowered = name.strip().translate(_D_STROKE).lower()
    decomposed = unicodedata.normalize("NFD", lowered)
    without_marks = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return " ".join(without_marks.split())


@dataclass(frozen=True)
class Member:
    """Một thành viên tham dự.

    role: ``chair`` (chủ trì), ``secretary`` (thư ký) hoặc ``member``.
    """

    name: str
    title: str
    role: str = "member"


@dataclass(frozen=True)
class Roster:
    """Danh sách thành phần của một cuộc họp."""

    meeting_date: str
    members: tuple[Member, ...] = field(default_factory=tuple)

    def find(self, name: str) -> Member | None:
        """Tìm thành viên theo tên (không phân biệt dấu/hoa thường)."""
        target = normalize_name(name)
        for member in self.members:
            if normalize_name(member.name) == target:
                return member
        return None

    def resolve_speaker(self, label: str | None) -> Member | None:
        """Trả về thành viên tương ứng nhãn người nói, hoặc ``None`` nếu lạ."""
        if not label:
            return None
        return self.find(label)

    def unmatched_speakers(self, labels: list[str]) -> list[str]:
        """Các nhãn không khớp thành viên nào — cần người xác minh."""
        return [label for label in labels if self.resolve_speaker(label) is None]

    def chair(self) -> Member | None:
        return next((m for m in self.members if m.role == "chair"), None)

    def secretary(self) -> Member | None:
        return next((m for m in self.members if m.role == "secretary"), None)


BOARD_MEETING_2026_12_07 = Roster(
    meeting_date="07/12/2026",
    members=(
        Member("Lưu Thị Thùy Trang", "Chủ tịch Hội đồng quản trị", "chair"),
        Member("Nguyễn Hoài Vũ", "Trưởng Ban Kiểm soát", "member"),
        Member("Trần Bảo Trâm", "Giám đốc Vận hành (COO)", "member"),
        Member("Phạm Thị Hồng Ngọc", "Thư ký cuộc họp", "secretary"),
    ),
)
