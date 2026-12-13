"""Chuyển đổi giữa số giây và timecode dùng cho truy vết.

Không phụ thuộc thư viện bên ngoài. Mỗi giá trị xuất ra là timestamp có thể
đưa lại vào `parse_hms` và nhận đúng số giây ban đầu (round-trip).
"""

from __future__ import annotations

import re

_TIMECODE_RE = re.compile(
    r"^(?P<hour>[0-9]{1,2}):(?P<minute>[0-5][0-9]):(?P<second>[0-5][0-9])"
    r"(?:\.(?P<ms>[0-9]{1,3}))?$"
)


def format_hms(seconds: float) -> str:
    """Trả về ``HH:MM:SS`` (làm tròn xuống giây).

    Giữ nguyên thứ tự thời gian; dùng cho hiển thị và gắn nhãn tài liệu.
    """
    if seconds < 0:
        raise ValueError("seconds must be non-negative")
    total = int(seconds)
    hour, remainder = divmod(total, 3600)
    minute, sec = divmod(remainder, 60)
    return f"{hour:02d}:{minute:02d}:{sec:02d}"


def format_hms_ms(seconds: float) -> str:
    """Trả về ``HH:MM:SS.mmm`` (làm tròn đến mili-giây gần nhất)."""
    if seconds < 0:
        raise ValueError("seconds must be non-negative")
    total_ms = round(seconds * 1000)
    hour, remainder = divmod(total_ms, 3_600_000)
    minute, remainder = divmod(remainder, 60_000)
    sec, ms = divmod(remainder, 1000)
    return f"{hour:02d}:{minute:02d}:{sec:02d}.{ms:03d}"


def parse_hms(timecode: str) -> float:
    """Chuyển ``HH:MM:SS`` hoặc ``HH:MM:SS.mmm`` về số giây (float)."""
    match = _TIMECODE_RE.match(timecode.strip())
    if not match:
        raise ValueError(f"invalid timecode: {timecode!r}")
    hour = int(match.group("hour"))
    minute = int(match.group("minute"))
    second = int(match.group("second"))
    ms = match.group("ms")
    milliseconds = int((ms or "0").ljust(3, "0")[:3])
    return hour * 3600 + minute * 60 + second + milliseconds / 1000.0
