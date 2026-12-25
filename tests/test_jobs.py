import unittest
from pathlib import Path

from app.jobs import build_transcribe_command


class TestBuildTranscribeCommand(unittest.TestCase):
    def setUp(self) -> None:
        self.audio = Path("uploads") / "meeting.m4a"
        self.out = Path("transcripts")

    def test_frozen_reexecutes_exe_with_transcribe_mode(self) -> None:
        cmd = build_transcribe_command(
            self.audio,
            "large-v3",
            self.out,
            Path("data"),
            frozen=True,
            executable="C:/BBH/BBH.exe",
        )
        self.assertEqual(
            cmd,
            [
                "C:/BBH/BBH.exe",
                "--transcribe",
                str(self.audio),
                "--model",
                "large-v3",
                "--output-dir",
                str(self.out),
            ],
        )

    def test_dev_calls_script_with_current_python(self) -> None:
        cmd = build_transcribe_command(
            self.audio,
            "large-v3",
            self.out,
            Path("repo"),
            frozen=False,
            executable="python",
        )
        self.assertEqual(
            cmd,
            [
                "python",
                str(Path("repo") / "scripts" / "transcribe.py"),
                str(self.audio),
                "--model",
                "large-v3",
                "--output-dir",
                str(self.out),
            ],
        )
        self.assertNotIn("--transcribe", cmd)


if __name__ == "__main__":
    unittest.main()
