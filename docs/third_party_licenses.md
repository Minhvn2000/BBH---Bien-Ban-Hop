# Giấy phép & thành phần bên thứ ba — gói BBH (Windows)

Ngày rà soát: 25/12/2026. Phạm vi: `dist/BBH/` (PyInstaller one-folder) dựng từ `.venv` local, Python 3.11, theo `requirements.txt` + `constraints.txt` + `requirements-dev.txt`.

> **Trạng thái: `[CẦN XÁC MINH]`** — tài liệu này ghi nhận bằng chứng kỹ thuật, **không phải kết luận pháp lý** và chưa đủ cơ sở để khẳng định gói đã tuân thủ đầy đủ nghĩa vụ giấy phép. **Chưa phát hành gói ra ngoài đơn vị** cho tới khi chủ dự án/người có thẩm quyền chốt hướng xử lý.

## Kết luận nhanh (theo bằng chứng kiểm tra)

- Gói **không** chứa CLI `ffmpeg.exe`/`ffprobe.exe` và **không** chứa model weights STT.
- Gói **có** phân phối lại **thư viện FFmpeg** đi kèm wheel PyAV (`av==18.1.1`) trong `dist/BBH/_internal/av.libs/`.
  - Danh sách file đã kiểm tra gồm `avcodec-62-*.dll`, `avformat-62-*.dll`, `avfilter-11-*.dll`, `avutil-60-*.dll`, `swresample-6-*.dll`, `swscale-9-*.dll`, và các thư viện codec/khác như `libx264-165-*.dll`, `libx265-*.dll`, `libvpx-1-*.dll`, `libSvtAv1Enc-*.dll`, `libdav1d-*.dll`, `libopus-*.dll`, `libwebp-*.dll`.
  - Metadata của PyAV ghi `License-Expression: BSD-3-Clause`. Thư mục `av-18.1.1.dist-info/licenses/` trong wheel chỉ có giấy phép của PyAV (`LICENSE.txt`, `AUTHORS.*`); **không thấy** văn bản giấy phép/nguồn tương ứng cho FFmpeg hoặc x264/x265 trong wheel.
  - Chưa xác định cấu hình build chính xác của các thư viện FFmpeg trong wheel và nghĩa vụ phân phối lại (LGPL/GPL, thông báo bản quyền, cung cấp mã nguồn/offer nguồn nếu áp dụng).
- Vì vậy không được mô tả gói là "không nhúng/phân phối lại FFmpeg" ở mức thư viện; chỉ đúng khi nói "không kèm CLI `ffmpeg`/`ffprobe` và không kèm model".

## Thành phần runtime chính (metadata từ `.dist-info`)

Phiên bản đầy đủ (kể cả dependency gián tiếp) được pin trong `constraints.txt`. Bảng dưới chỉ là metadata ghi nhận từ gói cài, **chưa đối chiếu toàn bộ văn bản giấy phép**:

| Thành phần | Phiên bản | Giấy phép theo metadata |
|---|---|---|
| faster-whisper | 1.2.1 | MIT |
| ctranslate2 | 4.9.2 | MIT |
| onnxruntime | 1.32.0 | MIT |
| PyAV (`av`) | 18.1.1 | BSD-3-Clause (kèm FFmpeg libraries/codecs trong `av.libs` — xem trên) |
| tokenizers | 0.23.3 | Apache-2.0 (classifier) |
| huggingface_hub | 2.7.0 | Apache-2.0 |
| NumPy | 2.4.6 | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 |
| FastAPI | 0.168.3 | MIT |
| Starlette | 1.11.1 | BSD-3-Clause |
| uvicorn | 0.58.0 | BSD-3-Clause |
| python-multipart | 0.0.37 | Apache-2.0 |
| python-docx | 1.2.0 | MIT |
| pydantic / pydantic_core | 2.14.4 / 2.50.5 | MIT |
| lxml | 6.2.1 | BSD-3-Clause |
| tqdm | 4.70.1 | MPL-2.0 AND MIT |
| PyYAML | 6.0.4 | MIT |

Các gói gián tiếp khác trong `constraints.txt` (ví dụ `httpx2`, `httpcore2`, `protobuf`, `flatbuffers`, `hf-xet`, `opentelemetry-api`, `click`, `colorama`, `idna`, `anyio`, `h11`, `fsspec`, `filelock`, `truststore`, `typing_extensions`, ...) chưa được rà từng văn bản giấy phép — `[CẦN XÁC MINH]`.

## Build-time (không phải dependency runtime)

- **PyInstaller 6.22.3**: GPL-2.0-or-later kèm **Bootloader Exception** cho phép nhúng bootloader để đóng gói; `pyinstaller-hooks-contrib` Apache-2.0/GPL-2.0. Chỉ dùng lúc build, không phải dependency runtime của app. Nguồn đã đối chiếu: `https://raw.githubusercontent.com/pyinstaller/pyinstaller/develop/COPYING.txt` (25/12/2026). Ghi chú: bản thân PyInstaller không được phân phối lại trong `dist/BBH/` ở dạng cài đặt, nhưng bootloader được nhúng vào `BBH.exe`.

## Model STT

- Không nằm trong gói. Lần chạy STT đầu tiên tải model từ Hugging Face (mặc định `Systran/faster-whisper-large-v3`, README dự án ghi nhận MIT theo thông tin model card tại thời điểm 17/12/2026 — chưa đối chiếu lại văn bản giấy phép trong đợt rà soát này `[CẦN XÁC MINH]`).

## Việc cần làm trước khi phát hành ra ngoài đơn vị

1. `[CẦN XÁC MINH]` Chốt hướng xử lý giấy phép cho FFmpeg libraries trong `av.libs`, ví dụ:
   - **(A)** Rà soát pháp lý đầy đủ, kèm đầy đủ thông báo bản quyền/giấy phép và cung cấp nguồn/offer nguồn cho các thành phần GPL/LGPL nếu nghĩa vụ áp dụng; hoặc
   - **(B)** Dùng bản build PyAV/FFmpeg chỉ gồm thành phần LGPL (không kèm codec GPL như x264/x265) rồi build và kiểm tra lại; hoặc
   - **(C)** Không nhúng PyAV/FFmpeg libraries, chuyển sang dùng `ffmpeg`/`ffprobe` cài ngoài (thay đổi code decode audio) rồi build lại.
2. Rà soát giấy phép các gói gián tiếp còn lại trong `constraints.txt` và bổ sung tài liệu thông báo bên thứ ba đầy đủ vào gói trước khi phát hành.
3. Cập nhật tài liệu này, `README.md`, `packaging/BBH.spec` và quy trình phát hành sau khi chốt hướng xử lý.
