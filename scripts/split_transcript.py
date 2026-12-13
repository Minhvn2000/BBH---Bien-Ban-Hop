"""Tách transcript thô thành các khối thời gian để đọc/tổng hợp từng phần.

    .\.venv\Scripts\python.exe scripts\split_transcript.py transcripts\testduan.raw.json --window 900

Ghi ra ``chunks/`` (mặc định cạnh file nguồn): mỗi file là một cửa sổ thời gian,
giữ timestamp từng dòng để truy vết.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from bienban.schema import TranscriptSegment
from bienban.timecode import format_hms
from bienban.transcript import render_transcript, split_by_window
from bienban.roster import BOARD_MEETING_2026_12_07 as ROSTER


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Chia transcript thô thành khối thời gian")
    parser.add_argument("raw_json")
    parser.add_argument("--window", type=float, default=900.0, help="độ dài mỗi khối (giây)")
    parser.add_argument("--output-dir", default=None)
    args = parser.parse_args(argv)

    source = Path(args.raw_json)
    payload = json.loads(source.read_text(encoding="utf-8"))
    segments = [
        TranscriptSegment(
            start_seconds=item["start"],
            end_seconds=item["end"],
            text=item["text"],
            speaker=item.get("speaker"),
        )
        for item in payload["segments"]
    ]

    output_dir = Path(args.output_dir) if args.output_dir else source.parent / "chunks"
    output_dir.mkdir(parents=True, exist_ok=True)

    windows = split_by_window(segments, window_seconds=args.window)
    for number, window in enumerate(windows, start=1):
        start = format_hms(window[0].start_seconds).replace(":", "")
        end = format_hms(window[-1].end_seconds).replace(":", "")
        path = output_dir / f"{number:02d}_{start}-{end}.txt"
        path.write_text(render_transcript(window, ROSTER), encoding="utf-8")
        print(f"{path}  ({len(window)} đoạn)")

    print(f"Tổng: {len(segments)} đoạn / {len(windows)} khối.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
