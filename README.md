# Biên Bản Họp (BBH) — từ ghi âm

Chuyển bản ghi âm cuộc họp Hội đồng quản trị (tiếng Việt) thành:

1. **Transcript đã biên tập** — bỏ từ thừa/câu lặp, không đổi nội dung phát biểu.
2. **File Word biên bản** — nội dung thảo luận, ý kiến từng thành viên, kết luận, phân công nhiệm vụ kèm thời hạn; **áp dụng thể thức Nghị định 30/2020/NĐ-CP theo quyết định của đơn vị** (chưa xác nhận loại hình tổ chức nên không gọi là "đúng thể thức NĐ30" hay "bắt buộc theo NĐ30").

Cuộc họp 07/12/2026, 4 thành viên (xem `bienban/roster.py`).

## Dùng ngay trên Windows (bản đóng gói `BBH.exe`)

Không cần cài Python. Bản đóng gói **nhẹ**: không kèm CLI `ffmpeg.exe`/`ffprobe.exe`, không kèm model STT; dữ liệu họp vẫn xử lý local.

> **Lưu ý giấy phép `[CẦN XÁC MINH]`:** gói **có** phân phối lại thư viện FFmpeg đi kèm PyAV (`av.libs`, gồm codec như `libx264`/`libx265`) dù không có CLI `ffmpeg`/`ffprobe`. Chưa xác minh đủ nghĩa vụ giấy phép để phát hành ra ngoài đơn vị; chỉ dùng nội bộ để thử nghiệm cho tới khi chốt. Chi tiết & phương án: `docs/third_party_licenses.md` (bản trong gói: `_internal/third_party_licenses.md`).

### Tải và chạy

1. Vào GitHub Actions → workflow **Build Windows app (BBH.exe)** → chọn lần chạy mới nhất → tải artifact `BBH-windows` (GitHub đóng gói sẵn thành file `BBH-windows.zip`).
   - Link: `https://github.com/Minhvn2000/BBH---Bien-Ban-Hop/actions/workflows/build-windows.yml`
   - Artifact chỉ có sau khi workflow chạy thành công (push lên `main` hoặc bấm **Run workflow**).
2. Giải nén **toàn bộ** file trong zip vào một thư mục riêng, ví dụ `BBH`, sao cho `BBH.exe` nằm cạnh thư mục `_internal`; không kéo riêng file `.exe` ra ngoài.
3. Cài `ffmpeg` (cần cả `ffmpeg` và `ffprobe`), thêm vào `PATH`, kiểm tra bằng `ffmpeg -version` và `ffprobe -version`.
4. Nháy đúp `BBH\BBH.exe`. Cửa sổ console hiện địa chỉ local và tự mở trình duyệt (mặc định `http://127.0.0.1:8765`; nếu cổng bận app tự chọn cổng trống khác). **Giữ cửa sổ console mở** trong lúc dùng; đóng cửa sổ để thoát app.
5. Lần chạy STT đầu tiên sẽ tải model `large-v3` (~3,1 GB) về cache máy; sau đó chạy local. Audio/transcript/biên bản **không được upload**.
6. (Tùy chọn) Bước **AI điền nháp biểu mẫu** cần cài Ollama và `ollama pull <model>`; app tự lấy danh sách model đang có trên máy để bạn chọn trong ô thả xuống (không cần gõ/copy tên model). Không cài vẫn dùng được chế độ **không AI** (điền form thủ công + xuất DOCX). Kết quả AI chỉ là **bản nháp** để bạn rà soát, sửa lại.

### Dữ liệu và đầu ra

- Bản đóng gói ghi vào `%LOCALAPPDATA%\BBH\`:
  - `uploads\` — file ghi âm đã chọn
  - `transcripts\` — `*.raw.json`, `*.raw.txt`, `*.reviewed.json`
  - `output\` — `*_draft.docx`
- Bản chạy dev (từ mã nguồn) vẫn dùng `uploads/`, `transcripts/`, `output/` trong thư mục repo như trước.
- DOCX xuất ra luôn là **BẢN NHÁP - KHÔNG DÙNG CHÍNH THỨC**, cần người phụ trách rà soát trước khi dùng.
- Có thể sao chép thư mục `BBH` sang chỗ khác; dữ liệu người dùng nằm ở `%LOCALAPPDATA%\BBH\`, không nằm trong thư mục cài đặt.
- Tránh mở nhiều cửa sổ `BBH.exe` cùng lúc (chưa có khóa single-instance) để không ghi đè file dùng chung.

### Kiểm tra nhanh & tùy chọn

```powershell
.\BBH\BBH.exe --selftest                 # import runtime + asset VAD + DOCX mẫu + UI + quyền ghi dữ liệu
.\BBH\BBH.exe --no-browser --port 8765   # không tự mở trình duyệt / chọn cổng
```

Kết quả mong đợi của `--selftest`: `BBH selftest: OK` (exit code 0). Lệnh này kiểm import (`faster_whisper`, `onnxruntime`, `docx`, ...), asset VAD `silero_vad_v6.onnx`, tạo được DOCX từ mẫu mặc định, file giao diện và quyền ghi dữ liệu. Nếu thiếu `ffmpeg`/`ffprobe`, selftest vẫn `OK` nhưng in **CẢNH BÁO** (STT sẽ không chạy cho tới khi cài đủ). App chỉ bind `127.0.0.1`, không phải server công khai.

### Lưu ý SmartScreen / bảo mật

- File `.exe` **chưa được ký số** nên Windows SmartScreen có thể cảnh báo. Chỉ chọn **More info → Run anyway** khi bạn tải đúng từ repo/artifact tin cậy của đơn vị.
- Không gửi audio/transcript/biên bản lên dịch vụ ngoài. Bước tải model chỉ tải trọng số model từ Hugging Face, không gửi dữ liệu cuộc họp.
- Bản macOS `.app` chưa có trong đợt này (PyInstaller không cross-compile từ Windows; sẽ build bằng GitHub Actions `macos-latest` hoặc máy Mac). Phần cài từ nguồn dưới đây vẫn dùng được trên macOS.

### Build lại bản Windows từ mã nguồn (dev)

Yêu cầu Python 3.11 và `ffmpeg`/`ffprobe` trong `PATH`. Các phiên bản dependency đã kiểm chứng được pin trong `constraints.txt` (được `requirements.txt` dẫn tự động, dùng chung local/CI):

```powershell
python -m pip install -r requirements-dev.txt
python -m PyInstaller --noconfirm --clean packaging\BBH.spec
.\dist\BBH\BBH.exe --selftest
python packaging\smoke_bundle.py dist\BBH\BBH.exe
Compress-Archive -Path dist\BBH\* -DestinationPath dist\BBH-windows.zip -Force
```

Hoặc đẩy code lên `main` / chạy tay workflow **Build Windows app (BBH.exe)**; artifact tên `BBH-windows` (lưu 14 ngày). CI chạy unittest, `--selftest` và smoke test đóng gói (dispatch `--transcribe` thiếu file, server local + `/api/health` + UI + `/static/app.js`, xuất thử DOCX nháp). CI **không** tải model/chạy STT thật để tránh phụ thuộc mạng lớn; STT với audio thật được kiểm tra thủ công/local.

- `pyinstaller` chỉ là dependency lúc build (GPL-2.0-or-later kèm Bootloader Exception; không phải dependency runtime của app).
- Gói không có CLI `ffmpeg`/`ffprobe` hay model weights, nhưng **có** phân phối lại thư viện FFmpeg/codec qua PyAV (`av.libs`) — trạng thái giấy phép `[CẦN XÁC MINH]` trước khi phát hành ra ngoài đơn vị; xem `docs/third_party_licenses.md`.

## Quyết định của chủ dự án (14/12/2026)

1. **Áp dụng thể thức NĐ30/2020/NĐ-CP** làm chuẩn trình bày biên bản, kể cả khi đơn vị không thuộc đối tượng bắt buộc. Cách ghi thống nhất: *"áp dụng thể thức NĐ30 theo quyết định của đơn vị"*. Không ghi "bắt buộc theo NĐ30" hoặc "tuân thủ NĐ30" khi chưa xác nhận loại hình tổ chức.
2. **Chưa có mẫu biên bản của đơn vị** → dùng **mẫu nội bộ** tham chiếu NĐ30 + nội dung Điều 158 Luật Doanh nghiệp làm mẫu tạm; thay bằng mẫu đơn vị khi được cấp. Mẫu tạm chỉ xuất ở trạng thái `draft`.
3. **Đã cho phép chạy pipeline trên file ghi âm thật** (`testduan.m4a`) để đánh giá chất lượng. Dữ liệu vẫn xử lý **local**, không upload ra ngoài.
4. **Đã cho phép tải/cài model nguồn mở có giấy phép permissive (MIT/BSD-3)** để cải thiện STT (17/12/2026). Đã tải `Systran/faster-whisper-large-v3` (MIT, ~3,15 GB) và `thoaibuiic/PhoWhisper-large-ct2` (nhãn MIT, ~3,09 GB).

### Đánh giá model STT (17/12/2026, 80 giây quanh 01:56:30–01:57:50)

Đối chiếu 9 giây người dùng xác nhận nghe được ("Ngọc sẽ chuyển giao cái phần này / bộ tài liệu số của cái này chưa / có rồi ạ / scan lên hết chưa / rồi ạ"):

| Model / cấu hình | Kết quả | Chọn? |
|---|---|---|
| `medium` (raw / lọc nhiễu / no-VAD / thêm gợi ý từ) | Sai "chuyển giao" → "chuyển đoán/chuyển lau"; sai "scan" → "scale" | ❌ |
| PhoWhisper-large-ct2 (bên thứ ba) | Nội dung khá nhưng **gộp mất mốc thời gian** (80 giây → 3 đoạn) | ❌ |
| **large-v3 (Systran, MIT), raw, VAD bật** | Đúng "chuyển giao", "scan lên hết chưa", "Rồi ạ"; 26 đoạn có timestamp | ✅ **chọn** |

Lưu ý: `large-v3` chạy chậm hơn `medium` (~1,3–1,7× thời gian thực trên CPU int8); vẫn có thể sai chữ/nhầm tên riêng → **bắt buộc người rà lại**.
- `large-v3` trên máy này chạy **12 luồng CPU bị chết không báo lỗi** (exit 1); `transcribe.py` mặc định `--cpu-threads 4`.
- **Ảo giác đã xác nhận**: cả `medium` và `large-v3` đều sinh câu "Hãy subscribe cho kênh La La School…" ở cuối đoạn cắt/khoảng lặng (gặp ở clip 0–60s và 01:59:49) → không phải lời người nói; không đưa vào biên bản, luôn rà soát.
- Đã chạy toàn bộ 121 phút theo **13 khối 10 phút, overlap 15 giây**, tự gộp thành `transcripts/testduan.raw.json`.

> **Pháp lý**: biên bản HĐQT công ty (nếu thuộc Luật Doanh nghiệp) phải đối chiếu **Điều 157** (điều kiện họp/biểu quyết) và **Điều 158** (nội dung biên bản). NĐ30 chỉ bắt buộc trực tiếp với cơ quan/tổ chức nhà nước và DNNN. Kết quả biểu quyết lưu **theo tên từng thành viên** (số phiếu chỉ là dẫn xuất). Ngoại lệ chữ ký (Điều 158 khoản 2) không được tự động áp dụng — chỉ chuyển kiểm tra thủ công. Xem `docs/Nghich_dinh_30_spec.md`.

## Trạng thái

| Stage | Nội dung | Trạng thái |
|-------|----------|------------|
| 1 | Đọc/chia đoạn audio (ffprobe/ffmpeg) | ✅ code + test |
| 2 | Speech-to-text local (faster-whisper `large-v3`) | 🔄 đã chọn model 17/12/2026; chạy toàn bộ 121 phút |
| 3 | Trích xuất thông tin | 🔄 thủ công có kiểm soát; LLM local **chưa được duyệt** |
| 4 | Sinh DOCX (python-docx) | ✅ code + test; dùng mẫu tạm tham chiếu NĐ30 (chưa có mẫu đơn vị) |
| — | Spec pháp lý & kiến trúc | ✅ baseline 13/12/2026 (Điều 157 Verified; Điều 158 khoản 2/4/5 Claimed) |
| — | Mẫu biên bản tạm (NĐ30 + Điều 158) | 📄 `docs/templates/mau_bien_ban_HDQT_ND30.md` — chỉ dùng `draft` |
| — | Biên tập transcript | 📄 quy tắc tại `docs/bien_tap_transcript.md` |
| — | Cổng chất lượng draft → reviewed → final | 📄 `docs/output_quality_gate.md` |
| — | Đóng gói Windows `BBH.exe` (bản nhẹ) | ✅ PyInstaller one-folder + workflow `Build Windows app (BBH.exe)`, artifact `BBH-windows` |

## Yêu cầu

- Python 3.11, `ffmpeg` trong PATH.
- `.venv` với `faster-whisper`, `python-docx` (đã cài; không thêm gói khác khi chưa được duyệt).

## Lệnh

```powershell
# test (157 test; đã xác nhận OK ngày 25/12/2026)
.\.venv\Scripts\python.exe -m unittest discover -s tests -t . -v

# Stage 2: transcribe (local, không upload)
.\.venv\Scripts\python.exe -u scripts\transcribe.py testduan.m4a --model large-v3

# chia transcript thành khối để đọc
.\.venv\Scripts\python.exe scripts\split_transcript.py transcripts\testduan.raw.json --window 900

# Stage 4: JSON -> DOCX
.\.venv\Scripts\python.exe scripts\build_docx.py output\bien_ban.json -o output\bien_ban.docx
.\.venv\Scripts\python.exe scripts\build_docx.py --print-template
```

## Nguyên tắc

- **Không bịa**: tên, chức vụ, số văn bản, người ký, thời hạn. Thiếu thì ghi `[CẦN XÁC MINH: ...]`.
- **Truy vết**: mỗi kết luận/nhiệm vụ gắn timestamp về transcript.
- **Bất biến**: transcript gốc không bị ghi đè (`*.raw.json` / `*.raw.txt`).
- **Bảo mật**: xử lý local; không đưa audio/transcript ra ngoài khi chưa được phép.
- **Người duyệt**: văn bản phải qua kiểm tra trước khi dùng chính thức.

Chi tiết quy ước: `AGENTS.md` và `ARCHITECTURE.md`.


## App local (B1 - cho nhân sự doanh nghiệp tự thao tác)

App web chạy local (`localhost`), hỗ trợ Windows + macOS, không upload dữ liệu.

### Cài 1 lần
1. Cài Python 3.11+.
2. Cài `ffmpeg` và bảo đảm có trong `PATH`.
3. (Tùy chọn, để dùng AI tóm tắt bước 3) Cài Ollama và `ollama pull <model>`.
4. Lấy mã nguồn từ GitHub (tải ZIP hoặc `git clone`).
5. Tạo môi trường và cài thư viện:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

```bash
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
```

> Có thể đưa link GitHub cho OpenCode và yêu cầu: "đọc README rồi cài giúp theo hướng dẫn cho máy tôi".

### Chạy app

```powershell
.\.venv\Scripts\python.exe scripts\run_app.py
```

```bash
./.venv/bin/python scripts/run_app.py
```

Mở `http://127.0.0.1:8765`.

### Ghi chú
- Lần chạy STT đầu tiên có thể tự tải model `large-v3` (~3.1 GB).
- Nếu chưa có Ollama, app vẫn chạy được ở chế độ **không AI** (nhập form thủ công + xuất Word nháp); danh sách model ở mục 3 được app lấy tự động từ Ollama để chọn thay vì gõ tên.
- Kết quả AI ở mục 3 ("AI điền nháp biểu mẫu") chỉ là **bản nháp** gợi ý để điền sẵn các ô; bắt buộc người rà soát, đối chiếu transcript và sửa thông tin sai/không có căn cứ trước khi xuất Word.
- Đầu ra là `*_draft.docx` (BẢN NHÁP), cần người rà soát trước khi dùng chính thức.
