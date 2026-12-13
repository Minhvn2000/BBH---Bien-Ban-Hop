"""Stage 1: đọc thông tin audio và trích đoạn bằng ffprobe/ffmpeg.

Không upload gì. Toàn bộ xử lý trên máy.
"""

from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass
from pathlib import Path

LOW_BITRATE_THRESHOLD = 96_000


@dataclass(frozen=True)
class AudioInfo:
    """Thông tin kỹ thuật của file audio."""

    path: str
    duration_seconds: float
    codec: str
    sample_rate: int
    channels: int
    bit_rate: int | None = None

    @property
    def is_mono(self) -> bool:
        return self.channels == 1

    @property
    def is_low_bitrate(self) -> bool:
        return self.bit_rate is not None and self.bit_rate < LOW_BITRATE_THRESHOLD


def parse_ffprobe_output(payload: str, path: str) -> AudioInfo:
    """Parse JSON của ``ffprobe``; lỗi rõ ràng nếu thiếu dữ liệu bắt buộc."""
    try:
        data = json.loads(payload)
    except json.JSONDecodeError as exc:
        raise ValueError(f"ffprobe trả về JSON không hợp lệ cho {path}") from exc

    try:
        stream = data["streams"][0]
        duration = float(data["format"]["duration"])
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise ValueError(f"ffprobe thiếu duration/stream cho {path}") from exc

    raw_bit_rate = data["format"].get("bit_rate")
    return AudioInfo(
        path=path,
        duration_seconds=duration,
        codec=str(stream.get("codec_name", "unknown")),
        sample_rate=int(stream.get("sample_rate", 0)),
        channels=int(stream.get("channels", 0)),
        bit_rate=int(raw_bit_rate) if raw_bit_rate else None,
    )


def probe(path: str | Path, run=subprocess.run) -> AudioInfo:
    """Gọi ffprobe thật và trả về :class:`AudioInfo`."""
    target = str(path)
    result = run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration,bit_rate:stream=codec_name,sample_rate,channels",
            "-of",
            "json",
            target,
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return parse_ffprobe_output(result.stdout, path=target)


def ffmpeg_extract_args(source: str, destination: str, start: float, duration: float) -> list[str]:
    """Dựng lệnh ffmpeg cắt đoạn, chuẩn hóa 16 kHz mono — định dạng tốt cho STT."""
    if start < 0:
        raise ValueError("start must be non-negative")
    if duration <= 0:
        raise ValueError("duration must be positive")
    return [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-nostdin",
        "-y",
        "-ss",
        f"{start:.3f}",
        "-t",
        f"{duration:.3f}",
        "-i",
        source,
        "-vn",
        "-ac",
        "1",
        "-ar",
        "16000",
        "-c:a",
        "pcm_s16le",
        destination,
    ]
