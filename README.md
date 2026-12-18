# Biên Bản Họp (BBH) — từ ghi âm

Chuyển bản ghi âm cuộc họp Hội đồng quản trị (tiếng Việt) thành:

1. **Transcript đã biên tập** — bỏ từ thừa/câu lặp, không đổi nội dung phát biểu.
2. **File Word biên bản** — nội dung thảo luận, ý kiến từng thành viên, kết luận, phân công nhiệm vụ kèm thời hạn; **áp dụng thể thức Nghị định 30/2020/NĐ-CP theo quyết định của đơn vị** (chưa xác nhận loại hình tổ chức nên không gọi là "đúng thể thức NĐ30" hay "bắt buộc theo NĐ30").

Cuộc họp 07/12/2026, 4 thành viên (xem `bienban/roster.py`).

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

## Yêu cầu

- Python 3.11, `ffmpeg` trong PATH.
- `.venv` với `faster-whisper`, `python-docx` (đã cài; không thêm gói khác khi chưa được duyệt).

## Lệnh

```powershell
# test (106 test; đã xác nhận OK ngày 13/12/2026)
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
- Nếu chưa có Ollama, app vẫn chạy được ở chế độ **không AI** (nhập form thủ công + xuất Word nháp).
- Đầu ra là `*_draft.docx` (BẢN NHÁP), cần người rà soát trước khi dùng chính thức.
