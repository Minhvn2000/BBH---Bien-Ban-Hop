# AGENTS.md

## Mục tiêu
Chuyển bản ghi âm cuộc họp tiếng Việt (~2 giờ) thành biên bản cuộc họp HĐQT `.docx` có thể dùng được, qua pipeline 4 stage: xử lý audio → speech-to-text → LLM trích xuất thông tin → sinh DOCX.

Trạng thái: **DEV — đã có audio thật và yêu cầu nghiệp vụ**. Đã có code Stage 1/2/4 + test; đang chọn model STT; chưa có mẫu DOCX của đơn vị. **Chưa xác nhận loại hình pháp lý tổ chức** (CTCP tư nhân/DNNH/khác) nên chưa chốt căn cứ thể thức bắt buộc. Spec pháp lý & kiến trúc đã được chấp nhận làm **baseline (13/12/2026)**; bước tiếp theo là xác nhận nghiệp vụ + quyền xử lý audio, không mở rộng spec thêm.

## Mốc dự án (13/12/2026)

| # | Mốc | Trạng thái |
|---|---|---|
| 1 | Research & Reuse | ✅ Hoàn thành |
| 2 | Legal & Architecture Specification | ✅ Hoàn thành baseline (Điều 157 Verified; Điều 158 khoản 2/4/5 còn Claimed) |
| 3 | Business Requirement Confirmation | ⏳ Chờ xác nhận loại hình tổ chức, mẫu biên bản, Điều lệ, quyền xử lý dữ liệu |
| 4 | Local Audio Processing | 🔄 Đang chạy thử 5 phút trên audio thật (14/12/2026); full 2 giờ chưa chạy |
| 5 | AI Extraction & DOCX | ⏳ Chưa đánh giá trên dữ liệu thật |

## Phân biệt pháp lý (bắt buộc đọc trước khi chốt mẫu)

Ba loại văn bản phải phân biệt, không thay thế nhau: (1) biên bản cuộc họp chung; (2) biên bản họp HĐQT — Luật DN Điều 157 + 158; (3) văn bản hành chính — NĐ30.

- **Nghị định 30/2020/NĐ-CP, Điều 2 — ba mức, không phải hai:**
  - Khoản 1: **bắt buộc trực tiếp** với cơ quan/tổ chức nhà nước và doanh nghiệp nhà nước.
  - Khoản 2: **chỉ liệt kê** tổ chức chính trị, chính trị - xã hội, xã hội, xã hội - nghề nghiệp — được "căn cứ" NĐ30 để **tự** áp dụng phù hợp. Đây là danh sách **đóng**.
  - Không được suy rộng khoản 2 thành "mọi tổ chức khác". **Không** có "tổ chức kinh tế" trong khoản 2.
  - Doanh nghiệp tư nhân tự chọn thể thức NĐ30 **không** làm biên bản HĐQT của họ trở thành văn bản hành chính thuộc phạm vi bắt buộc của NĐ30. Chỉ được ghi "tham chiếu NĐ30 theo quy chế nội bộ".
- **Luật Doanh nghiệp 2020, Điều 157** (điều kiện họp/thông qua — tách biệt với Điều 158): quorum lần 1 ≥ 3/4 tổng số thành viên HĐQT; triệu tập lần 2 trong 07 ngày với quorum > 1/2; 5 hình thức tham dự được công nhận; ủy quyền phải được đa số thành viên HĐQT chấp thuận; thông qua theo đa số thành viên **dự họp** trừ khi Điều lệ quy định cao hơn; phiếu ngang nhau theo ý kiến Chủ tịch HĐQT. **Đã Verified 13/12/2026** — đối chiếu 8 yêu cầu với khoản 8–12, VBHN 67/VBHN-VPQH 15/08/2025. Thời hạn triệu tập lần 2 là trường riêng (`second_call_deadline`), không suy từ `meeting_call_number`.
- **Luật Doanh nghiệp 2020, Điều 158** (nội dung biên bản): tên/địa chỉ/MST; thời gian/địa điểm; mục đích/chương trình; từng thành viên dự họp/ủy quyền + **cách thức** dự họp, thành viên vắng + **lý do**; vấn đề thảo luận/biểu quyết; tóm tắt ý kiến **từng thành viên theo trình tự**; kết quả biểu quyết nêu rõ **thành viên** tán thành/không tán thành/không có ý kiến; vấn đề được thông qua + **tỷ lệ**; chữ ký chủ tọa và người ghi biên bản. Bổ sung: **khoản 2** — ngoại lệ khi chủ tọa/người ghi biên bản từ chối ký: chỉ **nhận diện + chuyển kiểm tra thủ công**, không tự động áp dụng; **khoản 4** — biên bản và tài liệu họp lưu tại trụ sở chính; **khoản 5** — biên bản song ngữ có hai bản hiệu lực như nhau, khác biệt thì bản tiếng Việt được áp dụng. (Khoản 2/4/5: Claimed, chưa đối chiếu nguyên văn.)
- **AI không bao giờ tuyên bố cuộc họp/nghị quyết "hợp lệ" về pháp lý.** Lớp `MeetingEvidenceChecker` (khái niệm; tên cũ `MeetingValidityValidator` đã bỏ) chỉ nêu dữ liệu có/thiếu, phép tính trên dữ liệu đã khai báo, và danh sách điểm cần người kiểm tra — luôn kèm `requires_human_legal_review = true`. **Kiểm tra khoản 8–12 Điều 157 không đồng nghĩa kiểm tra toàn bộ tính hợp lệ**: thẩm quyền triệu tập, thủ tục/thời hạn thông báo (khoản 3–7), Điều lệ và tài liệu ủy quyền vẫn do con người rà soát.
- Không tự kết luận pháp lý thay tổ chức. Khi thiếu căn cứ: đánh dấu `[CẦN XÁC MINH]` và hỏi.

## Nguyên tắc kỹ thuật thường trực (REUSE BEFORE BUILD)
- Trước khi viết tính năng mới, phải nghiên cứu xem đã có ứng dụng/thư viện/framework/mã nguồn mở nào đáp ứng chưa. Ưu tiên tái sử dụng và tích hợp hơn tự viết.
- Thứ tự ưu tiên: (1) dùng app có sẵn; (2) cấu hình/template; (3) mở rộng/plug-in; (4) fork/sửa mã nguồn **chỉ khi license cho phép rõ ràng**; (5) chỉ viết phần thiếu; (6) tự làm từ đầu chỉ khi có lý do.
- Bắt buộc kiểm tra LICENSE của repo, dependency, model weights, font/asset; kiểm tra điều kiện thương mại, attribution, sửa đổi/phân phối. Repo public ≠ open-source.
- Không copy code từ repo proprietary (ví dụ MICO360). Không fork/copy khi chưa xác minh license.
- Không tải/chạy binary/script từ nguồn chưa tin cậy. Không tự ý clone/tải mã nguồn bên ngoài khi chưa được duyệt.
- Không tuyên bố tuân thủ Nghị định 30/2020/NĐ-CP nếu chưa đối chiếu mẫu/thể thức thực tế; phân biệt "định dạng đẹp" với "đúng quy định".
- Không bịa kết quả đánh giá; mọi kết luận phải có bằng chứng (link, file, ngày kiểm tra) và ghi rõ Verified/Claimed/Unverified/Missing.

## Cổng chặn — dừng và hỏi trước khi làm
- Thêm dependency mới ngoài `faster-whisper` + `python-docx` (đã được đồng ý cài local vào `.venv`). Hỏi trước khi pip install bất cứ gói khác.
- Upload audio/transcript lên bất kỳ nền tảng bên ngoài nào. Mặc định **local-only**; chỉ được phép khi có xác nhận rõ ràng của đơn vị (ghi lại xác nhận đó vào PR/commit message).
- Tạo dữ liệu giả mô phỏng cuộc họp thật (audio họp, transcript họp, biên bản họp giả). Fixture tổng hợp không mô phỏng cuộc họp thì được.
- Bịa tên người, chức vụ, số văn bản, người ký, deadline, căn cứ pháp lý.
- Gán tên người phát biểu khi transcript không nói rõ (faster-whisper không diarization).
- Fork/copy mã nguồn repo bên ngoài khi chưa kiểm tra license và chưa được duyệt.

## Quy tắc nội dung (không thương lượng)
- Chính xác > tự động hóa. Human-in-the-loop: người phụ trách duyệt trước khi văn bản được dùng chính thức.
- Không bịa: tên người, chức vụ, tên cơ quan, số văn bản, người ký, deadline, số liệu.
- Chỉ ghi "kết luận/quyết định" khi transcript thể hiện rõ; ý kiến cá nhân và đề xuất phải giữ nguyên là ý kiến/đề xuất.
- Thông tin không xác định được → đánh dấu `[CẦN XÁC MINH: ...]`, không điền suy đoán.
- Mỗi kết luận/nhiệm vụ quan trọng phải truy vết được về timestamp của transcript/audio (data provenance).
- Transcript gốc là bất biến: không sửa/ghi đè; mọi bản biên tập phải là file riêng.
- Không suy đoán danh tính người nói từ kết quả diarization (`speaker_1`, `speaker_2`...).
- Không suy dữ kiện pháp lý từ lời nói trong họp: "mọi người nhất trí nhé" **không** phải kết quả biểu quyết; số người phát biểu **không** phải số thành viên dự họp.
- Không điền mặc định số phiếu 0 / tỷ lệ 100% / "toàn bộ tán thành".
- **Biểu quyết lưu theo tên từng thành viên**: `members_for[]`, `members_against[]`, `members_abstain[]` (kèm `evidence[]`); số phiếu chỉ là giá trị dẫn xuất, không thay thế danh sách tên. Không suy tên thành viên từ nhận dạng giọng nói — chỉ lấy từ phiếu biểu quyết/biên bản kiểm phiếu/nguồn xác nhận.
- **Không tự động xử lý ngoại lệ chữ ký** (Điều 158 khoản 2) và không tự dịch/coi bản dịch là bản chính khi lập biên bản song ngữ.

## Cổng chất lượng đầu ra (bắt buộc)

Ba trạng thái, không được nhảy cấp, hệ thống **không tự** gán `final`:

| Trạng thái | Được chứa `[CẦN XÁC MINH]` | Dùng chính thức |
|---|---|---|
| `draft` — BẢN NHÁP, KHÔNG DÙNG CHÍNH THỨC | Có | Không |
| `reviewed` — ĐÃ RÀ SOÁT, CHỜ PHÊ DUYỆT | Không | Không |
| `final` — có người duyệt (họ tên + ngày) | Không | Có |

**`reviewed` không chỉ là đã hết `[CẦN XÁC MINH]`.** Phải có: (1) người có trách nhiệm đối chiếu các trường bắt buộc; (2) bằng chứng cho kết luận và biểu quyết; (3) xác nhận thông tin lấy từ tài liệu ngoài audio; (4) trường không áp dụng được ghi rõ + lý do; (5) họ tên người rà soát + thời điểm rà soát. Không đủ các điều kiện trên thì vẫn là `draft`.

Chi tiết điều kiện chuyển trạng thái, nhãn trên DOCX và báo cáo rà soát: `docs/output_quality_gate.md`.
`build_docx.py --allow-incomplete` ⇒ đầu ra **chỉ** được coi là `draft`.

## Ba lớp dữ liệu (tách bạch, không ghi đè)

| Lớp | Nội dung | Quy tắc |
|---|---|---|
| **Raw** | Audio gốc, `*.raw.json`, `*.raw.txt` | Bất biến, chỉ ghi một lần, không sửa/ghi đè |
| **Processing** | Transcript đã hiệu đính, JSON trích xuất, timestamp, evidence, trạng thái xác minh | Được sửa có kiểm soát; luôn giữ liên kết về Raw |
| **Output** | DOCX draft/reviewed/final, báo cáo kiểm tra | Sinh từ Processing; không sửa tay nội dung rồi tuyên bố `final` |

Quy ước tên file: `*_draft.docx` → `*_reviewed.docx` → `*_final.docx`. Không ghi đè file của lớp trước.

## Thể thức văn bản
- Xác định đúng loại văn bản trước khi dựng DOCX. Phân biệt: (1) biên bản cuộc họp chung, (2) biên bản họp HĐQT (Luật DN Điều 157 + Điều 158), (3) văn bản hành chính theo NĐ30.
- Nếu dùng NĐ30 làm chuẩn trình bày: Times New Roman, Unicode, A4, lề 20–25/20–25/30–35/15–20mm. Nếu đơn vị **tự quyết định áp dụng** NĐ30 (kể cả khi không bắt buộc), ghi "áp dụng thể thức NĐ30 theo quyết định của đơn vị"; **không** ghi "bắt buộc theo NĐ30"/"tuân thủ NĐ30" khi chưa xác nhận loại hình tổ chức.
- Mẫu đơn vị đã phê duyệt > mẫu nội bộ. Chưa có mẫu đơn vị: được dùng **mẫu nội bộ** tham chiếu NĐ30 + nội dung Điều 158, nhưng đầu ra **chỉ là `draft`** và phải thay bằng mẫu đơn vị khi có.
- Mọi file text dùng UTF-8 để tránh lỗi tiếng Việt.

## Kiến trúc
- 4 stage độc lập, thay thế được, chạy lại được từng stage; mỗi stage xuất artifact có schema rõ ràng (đặc biệt transcript + timestamp).
- Stage 1 và 2 phải giữ timestamp, đúng thứ tự thời gian, và không mất nội dung ở ranh giới các đoạn audio.
- Stack đã dùng: Python 3.11 (`.venv`), `faster-whisper` (STT local, model **`large-v3`** — `Systran/faster-whisper-large-v3`, MIT, chốt 17/12/2026 sau khi so sánh `medium`/PhoWhisper-large/large-v3 trên 80 giây audio thật; xem README), `python-docx` (DOCX), `ffmpeg/ffprobe` (audio). **Chưa chốt**: LLM cho Stage 3 (Ollama cần duyệt riêng) và DOCX template của đơn vị.

## Cấu trúc workspace hiện tại
- `bienban/` — package lõi: `timecode.py`, `schema.py`, `roster.py`, `transcript.py`, `audio.py`, `format.py`, `media.py`, `docx_writer.py`, `serialization.py`, `validation.py`.
- `scripts/` — `transcribe.py` (Stage 2, local), `split_transcript.py`, `build_docx.py` (Stage 4).
- `tests/` — unittest, **106 tests** (đã chạy lại `Ran 106 tests ... OK`, exit 0, ngày 13/12/2026). Chi tiết lệnh ở `ARCHITECTURE.md`.
- `docs/` — `Nghich_dinh_30_spec.md`, `board_minutes_requirements.md`, `output_quality_gate.md`, `prompt_stage3_extract.md`, `bien_tap_transcript.md`, `RESEARCH_EXISTING_SOLUTIONS.md`, `REPOSITORY_TECHNICAL_REVIEW.md`, `REUSE_DECISION.md`, `templates/mau_bien_ban_HDQT_ND30.md`.
- `.venv/` — Python 3.11 + faster-whisper 1.2.1 + python-docx 1.2.0 (đã được duyệt).
- `testduan.m4a` — ghi âm thật, 2h01m21s, mono 48 kHz, AAC 68 kbps (bitrate thấp).
- `.gitignore` — chặn audio/transcript/docx thật; `.codetree/` là cache công cụ.

> Ghi chú kiểm chứng (13/12/2026): các tài liệu từng ghi "92 tests" (AGENTS.md cũ) và "106 test" (README). Không có bản ghi nào ghi "106/92". Con số đúng tại thời điểm rà soát là **106**; "92" là số cũ trước khi thêm test cho `docx_writer`/`media`/`serialization`/`validation`.

## Cách chạy
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -t . -v   # test
.\.venv\Scripts\python.exe scripts\transcribe.py testduan.m4a --model large-v3
.\.venv\Scripts\python.exe scripts\build_docx.py output\bien_ban.json -o output\bien_ban.docx
```

- Đã có **Git** (khởi tạo baseline 13/12/2026; `.gitignore` chặn audio/transcript/model weights/`.venv`); chưa có manifest, build, lint. Đừng đoán `pytest`/`npm test`.
- Không commit audio, transcript hoặc văn bản thật (dữ liệu nhạy cảm, privacy-first).

## Yêu cầu nghiệp vụ đã xác nhận (07/12/2026)
- **Loại văn bản**: Biên bản cuộc họp Hội đồng quản trị. Mẫu đơn vị sẽ cấp nếu có → chưa được tự chế mẫu.
- **Thành phần tham dự** (roster chính thức, dùng để đối chiếu — không suy đoán ngoài danh sách):
  - Bà Lưu Thị Thùy Trang — Chủ tịch HĐQT, **chủ trì**
  - Ông Nguyễn Hoài Vũ — Trưởng Ban Kiểm soát
  - Bà Trần Bảo Trâm — Giám đốc Vận hành (COO)
  - Bà Phạm Thị Hồng Ngọc — **Thư ký** cuộc họp
  Nếu transcript có người ngoài danh sách → phải đánh dấu, không tự gán.
- **Bàn giao**: (1) transcript đã biên tập (bỏ từ thừa/câu lặp, **không đổi nội dung phát biểu**); (2) file .docx biên bản đầy đủ nội dung thảo luận, ý kiến, kết luận, phân công, thời hạn.
- **Phải tách bạch**: người phát biểu / tổng hợp ý kiến / nội dung thảo luận / kết luận cuộc họp.
- **Mỗi kết luận, quyết định, nhiệm vụ** cần có: nội dung, người chịu trách nhiệm, thời hạn (nếu có), căn cứ thực hiện, timestamp.
- **Công cụ**: được dùng AI cho STT/biên tập/tổng hợp, nhưng dữ liệu HĐQT là nội bộ → mặc định chạy local.
- **Hạn**: càng sớm càng tốt, mốc bàn giao cụ thể chưa chốt.

## Quyết định bổ sung của chủ dự án (14/12/2026)

- **Áp dụng thể thức NĐ30/2020/NĐ-CP** làm chuẩn trình bày biên bản (tự nguyện, theo quyết định của đơn vị), kể cả khi không thuộc đối tượng bắt buộc. Cách ghi: *"áp dụng thể thức NĐ30 theo quyết định của đơn vị"*; không ghi "bắt buộc theo NĐ30"/"tuân thủ NĐ30" khi chưa xác nhận loại hình tổ chức.
- **Chưa có mẫu biên bản của đơn vị** → dùng **mẫu nội bộ** tham chiếu NĐ30 + nội dung Điều 158 làm mẫu tạm; đầu ra chỉ là `draft`; thay bằng mẫu đơn vị khi được cấp.
- **Đã cho phép chạy pipeline trên file ghi âm thật** (`testduan.m4a`) để đánh giá chất lượng. Vẫn **local-only**, không upload.
- **Đã cho phép tải/cài model nguồn mở giấy phép permissive (MIT/BSD-3)** (17/12/2026). Đã tải `Systran/faster-whisper-large-v3` (MIT) và `thoaibuiic/PhoWhisper-large-ct2` (nhãn MIT); chọn **large-v3** làm model STT vì đúng từ khóa và giữ timestamp tốt nhất trên đoạn thử.
- **Ghi chú kỹ thuật (17/12/2026)**: `large-v3` chạy 12 luồng CPU bị chết không báo lỗi → `transcribe.py` mặc định `--cpu-threads 4`; transcript full chạy theo khối 10 phút (overlap 15s) rồi gộp để không mất tiến độ khi bị ngắt. Đã xác nhận câu "subscribe La La School" là **ảo giác** của model (xuất hiện cả ở cuối clip 0–60s), không đưa vào biên bản.

## Câu hỏi pháp lý/cấu trúc còn mở (chặn chốt mẫu)
1. Tổ chức là **CTCP tư nhân, DNNH hay loại hình khác**? Có **quy chế nội bộ** áp dụng NĐ30 không? (quyết định căn cứ pháp lý chính: NĐ30 tham chiếu hay Luật DN Điều 157/158 bắt buộc).
2. Có **mẫu biên bản HĐQT đã phê duyệt** (bản ẩn thông tin nhạy cảm) không?
3. **Điều lệ công ty** quy định tỷ lệ thông qua nào (cao hơn luật hay không)?
4. Cuộc họp 07/12/2026 là **triệu tập lần 1 hay lần 2**? **Tổng số thành viên HĐQT** là bao nhiêu?
5. Có biểu quyết chính thức không? Nếu có: tiêu đề biểu quyết, **danh sách thành viên** tán thành/không tán thành/không ý kiến, tỷ lệ thông qua, biên bản kiểm phiếu.
6. Có thành viên vắng mặt/ủy quyền tham dự không? Lý do/cách tham dự/văn bản chấp thuận ủy quyền?
7. Thông tin cố định: tên công ty, địa chỉ trụ sở, mã số doanh nghiệp, số biên bản.

## Ngôn ngữ
Trao đổi và tài liệu dự án bằng tiếng Việt; text trong sản phẩm (DOCX, thông báo lỗi) cũng bằng tiếng Việt.
