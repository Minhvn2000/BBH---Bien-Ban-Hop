import io
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app


class HealthApiTests(unittest.TestCase):
    def test_health_reports_no_ai_when_ollama_missing(self) -> None:
        with patch("app.main.check_ollama", return_value=(False, [])), patch(
            "app.main.shutil.which", side_effect=lambda name: "C:/tools/ffmpeg.exe" if name == "ffmpeg" else None
        ):
            client = TestClient(app)
            res = client.get("/api/health")

        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertTrue(body["ok"])
        self.assertTrue(body["ffmpeg"])
        self.assertFalse(body["ollama"])
        self.assertTrue(body["mode_no_ai"])
        self.assertEqual(body["ollama_models"], [])


class TranscribeJobApiTests(unittest.TestCase):
    def test_transcribe_rejects_second_job_while_running(self) -> None:
        client = TestClient(app)
        with patch("app.main.job_manager.start_transcribe", side_effect=RuntimeError("Đang có phiên nhận dạng chạy.")):
            res = client.post(
                "/api/transcribe",
                files={"file": ("meeting.m4a", io.BytesIO(b"fake-audio"), "audio/mp4")},
                data={"model": "large-v3"},
            )
        self.assertEqual(res.status_code, 409)
        self.assertIn("Đang có phiên nhận dạng chạy", res.json()["detail"])

    def test_job_status_returns_done_and_raw_path(self) -> None:
        client = TestClient(app)
        fake = {"status": "done", "log_tail": "ok", "raw_json": "transcripts/meeting.raw.json", "error": None}
        with patch("app.main.job_manager.get_status", return_value=fake):
            res = client.get("/api/jobs/abc123")
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertEqual(body["status"], "done")
        self.assertEqual(body["raw_json"], "transcripts/meeting.raw.json")


if __name__ == "__main__":
    unittest.main()
