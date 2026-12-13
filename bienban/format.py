"""Hằng số thể thức theo Nghị định 30/2020/NĐ-CP (Phụ lục I).

Nguồn: khổ A4, lề trên/dưới 20–25 mm, lề trái 30–35 mm, lề phải 15–20 mm,
phông Times New Roman (Unicode), cỡ chữ nội dung 13–14.

Chỉ là dữ liệu + kiểm tra, không phụ thuộc thư viện DOCX nào.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import FrozenSet

A4_WIDTH_MM = 210.0
A4_HEIGHT_MM = 297.0

ALLOWED_MARGIN_TOP_MM = frozenset({20, 21, 22, 23, 24, 25})
ALLOWED_MARGIN_BOTTOM_MM = frozenset({20, 21, 22, 23, 24, 25})
ALLOWED_MARGIN_LEFT_MM = frozenset({30, 31, 32, 33, 34, 35})
ALLOWED_MARGIN_RIGHT_MM = frozenset({15, 16, 17, 18, 19, 20})
ALLOWED_FONT_SIZE_PT = frozenset({13, 14})

FONT_NAME = "Times New Roman"

# Đơn vị đo của python-docx là cm; đây là hàm đổi để Stage 4 dùng chung.
MM_PER_CM = 10.0


def mm_to_cm(millimetres: float) -> float:
    return millimetres / MM_PER_CM


@dataclass(frozen=True)
class DocFormat:
    """Thông số trình bày của một văn bản."""

    page_width_mm: float = A4_WIDTH_MM
    page_height_mm: float = A4_HEIGHT_MM
    margin_top_mm: float = 20.0
    margin_bottom_mm: float = 20.0
    margin_left_mm: float = 30.0
    margin_right_mm: float = 15.0
    font_name: str = FONT_NAME
    font_size_pt: float = 13.0

    def with_margin(
        self,
        top_mm: float | None = None,
        bottom_mm: float | None = None,
        left_mm: float | None = None,
        right_mm: float | None = None,
    ) -> "DocFormat":
        changes = {}
        if top_mm is not None:
            changes["margin_top_mm"] = top_mm
        if bottom_mm is not None:
            changes["margin_bottom_mm"] = bottom_mm
        if left_mm is not None:
            changes["margin_left_mm"] = left_mm
        if right_mm is not None:
            changes["margin_right_mm"] = right_mm
        return replace(self, **changes)

    def with_font_size(self, size_pt: float) -> "DocFormat":
        return replace(self, font_size_pt=size_pt)

    def with_page(self, width_mm: float, height_mm: float) -> "DocFormat":
        return replace(self, page_width_mm=width_mm, page_height_mm=height_mm)


def default_format() -> DocFormat:
    """Giá trị mặc định nằm trong khoảng cho phép (dùng cận dưới của lề)."""
    return DocFormat()


def _fmt_margin(value: float) -> str:
    return f"{value:g}"


def validate_format(fmt: DocFormat) -> list[str]:
    """Trả về danh sách lỗi thể thức (rỗng nếu hợp lệ)."""
    errors: list[str] = []

    if (fmt.page_width_mm, fmt.page_height_mm) != (A4_WIDTH_MM, A4_HEIGHT_MM):
        errors.append(
            f"khổ giấy phải là A4 ({A4_WIDTH_MM:g}x{A4_HEIGHT_MM:g} mm), "
            f"đang là {fmt.page_width_mm:g}x{fmt.page_height_mm:g} mm"
        )

    for label, value, allowed in (
        ("lề trên", fmt.margin_top_mm, ALLOWED_MARGIN_TOP_MM),
        ("lề dưới", fmt.margin_bottom_mm, ALLOWED_MARGIN_BOTTOM_MM),
        ("lề trái", fmt.margin_left_mm, ALLOWED_MARGIN_LEFT_MM),
        ("lề phải", fmt.margin_right_mm, ALLOWED_MARGIN_RIGHT_MM),
    ):
        if value not in allowed:
            errors.append(f"{label} phải trong khoảng {_range_text(allowed)} mm, đang là {_fmt_margin(value)} mm")

    if fmt.font_name != FONT_NAME:
        errors.append(f"phông chữ phải là {FONT_NAME}, đang là {fmt.font_name!r}")

    if fmt.font_size_pt not in ALLOWED_FONT_SIZE_PT:
        errors.append(f"cỡ chữ phải là {_range_text(ALLOWED_FONT_SIZE_PT)} pt, đang là {fmt.font_size_pt:g} pt")

    return errors


def _range_text(allowed: FrozenSet[float]) -> str:
    low, high = min(allowed), max(allowed)
    if low == high:
        return f"{low:g}"
    return f"{low:g}–{high:g}"
