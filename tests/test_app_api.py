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


if __name__ == "__main__":
    unittest.main()
