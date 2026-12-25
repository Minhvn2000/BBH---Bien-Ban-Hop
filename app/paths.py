"""Đường dẫn chạy dev và bản đóng gói (PyInstaller one-folder).

- Dev: dữ liệu làm việc nằm trong thư mục repo (giữ nguyên hành vi cũ).
- Frozen: tài nguyên read-only lấy từ ``sys._MEIPASS``; dữ liệu ghi vào
  thư mục người dùng theo hệ điều hành, không ghi vào thư mục cài đặt.
"""

from __future__ import annotations

import os
import platform
import sys
from collections.abc import Mapping
from pathlib import Path

APP_NAME = "BBH"


def is_frozen() -> bool:
    """True khi chạy từ executable do PyInstaller đóng gói."""
    return bool(getattr(sys, "frozen", False))


def project_root() -> Path:
    """Thư mục gốc mã nguồn khi chạy dev."""
    return Path(__file__).resolve().parent.parent


def resource_root() -> Path:
    """Thư mục tài nguyên read-only (static, ...)."""
    if is_frozen():
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            return Path(meipass)
        return Path(sys.executable).resolve().parent
    return project_root()


def user_data_root(
    platform_name: str | None = None,
    env: Mapping[str, str] | None = None,
    home: Path | None = None,
) -> Path:
    """Thư mục dữ liệu người dùng theo OS, đã gồm tên app ``BBH``."""
    system = platform_name or platform.system()
    environ = os.environ if env is None else env
    home_dir = Path.home() if home is None else Path(home)

    if system == "Windows":
        base = environ.get("LOCALAPPDATA") or environ.get("APPDATA")
        base_dir = Path(base) if base else home_dir / "AppData" / "Local"
    elif system == "Darwin":
        base_dir = home_dir / "Library" / "Application Support"
    else:
        base = environ.get("XDG_DATA_HOME")
        base_dir = Path(base) if base else home_dir / ".local" / "share"
    return base_dir / APP_NAME


def data_root() -> Path:
    """Nơi ghi dữ liệu làm việc: repo root khi dev, thư mục người dùng khi frozen."""
    if is_frozen():
        return user_data_root()
    return project_root()


def static_dir() -> Path:
    """Thư mục file giao diện tĩnh."""
    return resource_root() / "app" / "static"
