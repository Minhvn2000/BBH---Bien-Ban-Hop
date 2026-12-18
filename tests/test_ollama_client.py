import unittest
from unittest.mock import patch
from urllib.error import URLError

from app.ollama_client import check_ollama


class OllamaClientTests(unittest.TestCase):
    def test_check_ollama_false_on_connection_error(self) -> None:
        with patch("app.ollama_client.urllib.request.urlopen", side_effect=URLError("nope")):
            ok, models = check_ollama("http://127.0.0.1:11434")
        self.assertFalse(ok)
        self.assertEqual(models, [])


if __name__ == "__main__":
    unittest.main()
