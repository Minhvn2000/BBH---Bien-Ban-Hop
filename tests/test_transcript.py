"""Kiểm thử render/parse transcript kèm timestamp và nhãn người nói."""

import unittest

from bienban.roster import BOARD_MEETING_2026_12_07 as ROSTER
from bienban.schema import TranscriptSegment
from bienban.transcript import parse_transcript, render_transcript, split_by_window


class TestRenderTranscript(unittest.TestCase):
    def test_renders_timecode_and_speaker(self):
        segments = [TranscriptSegment(1.5, 3.0, "Nội dung kiểm thử", "Trần Bảo Trâm")]
        self.assertEqual(
            render_transcript(segments, ROSTER),
            "[00:00:01.500] Trần Bảo Trâm: Nội dung kiểm thử\n",
        )

    def test_marks_speaker_outside_roster(self):
        segments = [TranscriptSegment(0, 1, "Xin chào", "speaker_03")]
        rendered = render_transcript(segments, ROSTER)
        self.assertIn("speaker_03", rendered)
        self.assertIn("[CẦN XÁC MINH: người phát biểu]", rendered)

    def test_marks_missing_speaker(self):
        segments = [TranscriptSegment(0, 1, "Xin chào", None)]
        rendered = render_transcript(segments, ROSTER)
        self.assertIn("Không xác định", rendered)
        self.assertIn("[CẦN XÁC MINH: người phát biểu]", rendered)

    def test_keeps_input_order(self):
        segments = [
            TranscriptSegment(10, 11, "Sau", "Nguyễn Hoài Vũ"),
            TranscriptSegment(0, 1, "Trước", "Nguyễn Hoài Vũ"),
        ]
        lines = render_transcript(segments, ROSTER).splitlines()
        self.assertTrue(lines[0].startswith("[00:00:10.000]"))
        self.assertTrue(lines[1].startswith("[00:00:00.000]"))

    def test_empty_input_renders_empty_string(self):
        self.assertEqual(render_transcript([], ROSTER), "")


class TestParseTranscript(unittest.TestCase):
    def test_parses_rendered_line(self):
        segments = parse_transcript("[00:00:01.500] Trần Bảo Trâm: Nội dung kiểm thử\n")
        self.assertEqual(len(segments), 1)
        self.assertAlmostEqual(segments[0].start_seconds, 1.5)
        self.assertEqual(segments[0].text, "Nội dung kiểm thử")
        self.assertEqual(segments[0].speaker, "Trần Bảo Trâm")

    def test_keeps_colons_inside_text(self):
        segments = parse_transcript("[00:00:02.000] A: Giờ họp: 9h00\n")
        self.assertEqual(segments[0].text, "Giờ họp: 9h00")

    def test_skips_blank_lines(self):
        segments = parse_transcript("\n[00:00:01.000] A: x\n\n")
        self.assertEqual(len(segments), 1)

    def test_raises_with_line_number_on_malformed_line(self):
        with self.assertRaises(ValueError) as ctx:
            parse_transcript("[00:00:01.000] A: x\nkhông đúng định dạng\n")
        self.assertIn("2", str(ctx.exception))

    def test_round_trip_render_then_parse(self):
        original = [
            TranscriptSegment(0, 2.5, "Dòng một", "Trần Bảo Trâm"),
            TranscriptSegment(2.5, 5, "Dòng hai: có dấu hai chấm", "Nguyễn Hoài Vũ"),
        ]
        parsed = parse_transcript(render_transcript(original, ROSTER))
        self.assertEqual(len(parsed), 2)
        for before, after in zip(original, parsed):
            self.assertAlmostEqual(before.start_seconds, after.start_seconds)
            self.assertEqual(before.text, after.text)
            self.assertEqual(before.speaker, after.speaker)


class TestSplitByWindow(unittest.TestCase):
    def test_splits_into_time_windows(self):
        segments = [
            TranscriptSegment(0, 1, "a", "A"),
            TranscriptSegment(599, 600, "b", "A"),
            TranscriptSegment(600, 601, "c", "A"),
            TranscriptSegment(1205, 1210, "d", "A"),
        ]
        windows = split_by_window(segments, window_seconds=600)
        self.assertEqual([[s.text for s in window] for window in windows], [["a", "b"], ["c"], ["d"]])

    def test_keeps_order_and_all_text(self):
        segments = [TranscriptSegment(i * 60, i * 60 + 10, f"dong {i}", "A") for i in range(10)]
        windows = split_by_window(segments, window_seconds=180)
        flattened = [segment.text for window in windows for segment in window]
        self.assertEqual(flattened, [f"dong {i}" for i in range(10)])

    def test_empty_input_returns_no_windows(self):
        self.assertEqual(split_by_window([], window_seconds=600), [])

    def test_rejects_non_positive_window(self):
        with self.assertRaises(ValueError):
            split_by_window([TranscriptSegment(0, 1, "a")], window_seconds=0)


if __name__ == "__main__":
    unittest.main()
