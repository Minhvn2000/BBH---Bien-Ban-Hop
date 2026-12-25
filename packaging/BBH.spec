# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller one-folder cho BBH (Biên Bản Họp).

Bản nhẹ: chỉ gói code + Python deps. Không nhúng CLI ffmpeg/ffprobe, không
nhúng model STT. LƯU Ý: wheel PyAV (``av``) có sẵn thư viện FFmpeg
(``av.libs``, kể cả codec GPL như libx264/libx265) nên gói có phân phối lại
các thư viện đó — xem ``docs/third_party_licenses.md`` (chưa xác minh đủ
nghĩa vụ giấy phép trước khi phát hành ra ngoài đơn vị).
PyInstaller dùng lúc build (GPL-2.0-or-later + Bootloader Exception).
"""

from pathlib import Path

from PyInstaller.utils.hooks import collect_all, copy_metadata

ROOT = Path(SPECPATH).resolve().parent

datas = [
    (str(ROOT / "app" / "static"), "app/static"),
    (str(ROOT / "docs" / "third_party_licenses.md"), "."),
]
binaries = []
hiddenimports = ["scripts.transcribe"]

# Các gói có phần native/asset riêng hoặc import động — gom đủ để BBH.exe
# chạy được cả app lẫn tiến trình con `--transcribe`.
# `av` mang theo av.libs (FFmpeg shared libraries + codecs); không thể loại bỏ
# nếu vẫn dùng faster-whisper/PyAV — xem docs/third_party_licenses.md.
for distribution, package in (
    ("faster-whisper", "faster_whisper"),
    ("ctranslate2", "ctranslate2"),
    ("onnxruntime", "onnxruntime"),
    ("av", "av"),
    ("tokenizers", "tokenizers"),
    ("huggingface-hub", "huggingface_hub"),
):
    pkg_datas, pkg_binaries, pkg_hidden = collect_all(package)
    datas += pkg_datas
    binaries += pkg_binaries
    hiddenimports += pkg_hidden
    datas += copy_metadata(distribution)

hiddenimports = sorted(set(hiddenimports))

a = Analysis(
    [str(ROOT / "packaging" / "entry.py")],
    pathex=[str(ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["tkinter"],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="BBH",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="BBH",
)
