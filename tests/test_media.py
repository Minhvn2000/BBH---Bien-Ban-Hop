"""Kiểm thử lớp Stage 1: đọc thông tin audio và dựng lệnh ffmpeg."""

import unittest

from bienban.media import AudioInfo, ffmpeg_extract_args, parse_ffprobe_output

SAMPLE_FFPROBE = """
{
  "streams": [
    {"codec_name": "aac", "sample_rate": "48000", "channels": 1, "channel_layout": "mono"}
  ],
  "format": {"format_name": "mov,mp4,m4a", "duration": "7280.789333", "bit_rate": "68644"}
}
"""


class TestParseFfprobeOutput(unittest.TestCase):
    def test_parses_duration_and_stream(self):
        info = parse_ffprobe_output(SAMPLE_FFPROBE, path="a.m4a")
        self.assertAlmostEqual(info.duration_seconds, 7280.789333)
        self.assertEqual(info.codec, "aac")
        self.assertEqual(info.sample_rate, 48000)
        self.assertEqual(info.channels, 1)

    def test_keeps_path(self):
        self.assertEqual(parse_ffprobe_output(SAMPLE_FFPROBE, path="a.m4a").path, "a.m4a")

    def test_raises_when_duration_missing(self):
        with self.assertRaises(ValueError):
            parse_ffprobe_output('{"streams": [], "format": {}}', path="a.m4a")

    def test_raises_on_invalid_json(self):
        with self.assertRaises(ValueError):
            parse_ffprobe_output("không phải json", path="a.m4a")


class TestAudioInfo(unittest.TestCase):
    def test_is_mono_detects_single_channel(self):
        info = AudioInfo("a.m4a", 10.0, "aac", 48000, 1)
        self.assertTrue(info.is_mono)

    def test_low_bitrate_warning_flag(self):
        info = AudioInfo("a.m4a", 10.0, "aac", 48000, 1, bit_rate=68_644)
        self.assertTrue(info.is_low_bitrate)

    def test_normal_bitrate_is_not_low(self):
        info = AudioInfo("a.m4a", 10.0, "aac", 48000, 1, bit_rate=192_000)
        self.assertFalse(info.is_low_bitrate)


class TestFfmpegExtractArgs(unittest.TestCase):
    def test_builds_seek_and_duration(self):
        args = ffmpeg_extract_args("in.m4a", "out.wav", start=595.0, duration=600.0)
        self.assertEqual(args[0], "ffmpeg")
        self.assertIn("in.m4a", args)
        self.assertEqual(args[args.index("-ss") + 1], "595.000")
        self.assertEqual(args[args.index("-t") + 1], "600.000")
        self.assertEqual(args[-1], "out.wav")

    def test_output_is_16k_mono_wav_for_speech(self):
        args = ffmpeg_extract_args("in.m4a", "out.wav", start=0, duration=1)
        self.assertEqual(args[args.index("-ar") + 1], "16000")
        self.assertEqual(args[args.index("-ac") + 1], "1")

    def test_rejects_invalid_span(self):
        for start, duration in ((-1, 10), (0, 0)):
            with self.subTest(start=start, duration=duration):
                with self.assertRaises(ValueError):
                    ffmpeg_extract_args("in.m4a", "out.wav", start=start, duration=duration)


if __name__ == "__main__":
    unittest.main()
