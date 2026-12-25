import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app import paths


class TestDevPaths(unittest.TestCase):
    def test_dev_data_root_is_repo_root(self) -> None:
        repo_root = Path(__file__).resolve().parent.parent
        with patch.object(paths, "is_frozen", return_value=False):
            self.assertEqual(paths.data_root(), repo_root)

    def test_dev_static_dir_is_in_repo(self) -> None:
        repo_root = Path(__file__).resolve().parent.parent
        with patch.object(paths, "is_frozen", return_value=False):
            self.assertEqual(paths.static_dir(), repo_root / "app" / "static")


class TestUserDataRoot(unittest.TestCase):
    def test_windows_uses_localappdata(self) -> None:
        base = Path(tempfile.gettempdir()) / "bbh-localappdata"
        root = paths.user_data_root(
            platform_name="Windows",
            env={"LOCALAPPDATA": str(base)},
            home=Path(tempfile.gettempdir()),
        )
        self.assertEqual(root, base / "BBH")

    def test_windows_falls_back_to_home_appdata_local(self) -> None:
        home = Path(tempfile.gettempdir()) / "bbh-home"
        root = paths.user_data_root(platform_name="Windows", env={}, home=home)
        self.assertEqual(root, home / "AppData" / "Local" / "BBH")

    def test_macos_uses_application_support(self) -> None:
        home = Path(tempfile.gettempdir()) / "bbh-home"
        root = paths.user_data_root(platform_name="Darwin", env={}, home=home)
        self.assertEqual(root, home / "Library" / "Application Support" / "BBH")

    def test_linux_prefers_xdg_data_home(self) -> None:
        base = Path(tempfile.gettempdir()) / "bbh-xdg"
        home = Path(tempfile.gettempdir()) / "bbh-home"
        root = paths.user_data_root(platform_name="Linux", env={"XDG_DATA_HOME": str(base)}, home=home)
        self.assertEqual(root, base / "BBH")

    def test_linux_falls_back_to_local_share(self) -> None:
        home = Path(tempfile.gettempdir()) / "bbh-home"
        root = paths.user_data_root(platform_name="Linux", env={}, home=home)
        self.assertEqual(root, home / ".local" / "share" / "BBH")


class TestFrozenPaths(unittest.TestCase):
    def test_frozen_data_root_is_user_data_root(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            data = Path(td) / "data"
            with patch.object(paths, "is_frozen", return_value=True), patch.object(
                paths, "user_data_root", return_value=data
            ):
                self.assertEqual(paths.data_root(), data)

    def test_frozen_resource_and_static_come_from_meipass(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            with patch.object(paths, "is_frozen", return_value=True), patch.object(
                sys, "_MEIPASS", td, create=True
            ):
                self.assertEqual(paths.resource_root(), Path(td))
                self.assertEqual(paths.static_dir(), Path(td) / "app" / "static")


if __name__ == "__main__":
    unittest.main()
