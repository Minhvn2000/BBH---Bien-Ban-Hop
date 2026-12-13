# Đặc tả pháp lý & thể thức biên bản cuộc họp (cần đối chiếu trước khi chốt mẫu)

> **Cảnh báo**: Tài liệu này là bản ghi nghiên cứu để thiết kế dữ liệu/mẫu. **Không phải kết luận pháp lý**, không phải văn bản tư vấn pháp luật. Phải đối chiếu nguyên văn văn bản quy phạm và mẫu đơn vị trước khi dùng chính thức.
>
> Nhãn bằng chứng dùng trong tài liệu:
> - **Verified** — đã đọc nguyên văn/nguồn chính thống, ghi ngày kiểm tra.
> - **Claimed** — nguồn thứ cấp nói vậy, chưa đối chiếu nguyên văn.
> - **Unverified** — chưa kiểm chứng.
> - **Missing** — chưa có dữ liệu/tài liệu.

---

## 1. Ba loại văn bản phải phân biệt

| # | Loại | Căn cứ | Ghi chú |
|---|---|---|---|
| 1 | Biên bản cuộc họp chung | Không có căn cứ bắt buộc riêng; theo quy chế nội bộ | Dùng cho họp nội bộ không thuộc điều chỉnh của Luật DN |
| 2 | **Biên bản họp Hội đồng quản trị** | **Điều 157, Điều 158 Luật Doanh nghiệp 2020** (đối chiếu VBHN 67/VBHN-VPQH 15/08/2025) | Bắt buộc nếu tổ chức là công ty có HĐQT theo Luật DN |
| 3 | Văn bản hành chính | **Nghị định 30/2020/NĐ-CP** | Chỉ bắt buộc với đối tượng tại Điều 2 NĐ30 |

Ba loại này **không thay thế nhau**. Một biên bản HĐQT của công ty cổ phần tư nhân không tự động trở thành "văn bản hành chính theo NĐ30" chỉ vì trình bày theo mẫu NĐ30.

---

## 2. Nghị định 30/2020/NĐ-CP — phạm vi áp dụng (đã sửa lại)

**Trạng thái: Verified (nguồn: vbpl.vn/van-ban/chi-tiet/141142; văn bản trên Công báo; đối chiếu 13/12/2026. Nguyên văn đoạn trích: "Tổ chức chính trị, tổ chức chính trị - xã hội, tổ chức xã hội, tổ chức xã hội - nghề nghiệp căn cứ quy định của Nghị định này và các quy định của pháp luật có liên quan để áp dụng phù hợp với tổ chức mình.")**

### 2.1 Ba mức độ, không phải hai

| Mức | Đối tượng | Hệ quả |
|---|---|---|
| **A. Bắt buộc trực tiếp** | Cơ quan, tổ chức nhà nước; doanh nghiệp nhà nước (Điều 2 khoản 1) | Phải tuân thủ NĐ30 |
| **B. Có căn cứ áp dụng phù hợp** | Tổ chức chính trị, chính trị - xã hội, xã hội, xã hội - nghề nghiệp (Điều 2 khoản 2) | "Căn cứ" NĐ30 + pháp luật liên quan để **tự** áp dụng phù hợp với tổ chức mình |
| **C. Không được liệt kê** | Các tổ chức khác — **bao gồm doanh nghiệp tư nhân/công ty cổ phần không phải DNNN** | Không có căn cứ tại Điều 2; nếu dùng NĐ30 thì thuần túy **tự nguyện** |

### 2.2 Sửa lỗi diễn giải của bản trước

- ❌ **Sai**: "tổ chức kinh tế và các tổ chức khác căn cứ áp dụng phù hợp".
  → Khoản 2 **không** liệt kê "tổ chức kinh tế" và **không** có cụm "các tổ chức khác".
- ❌ **Sai**: suy ra "mọi tổ chức không phải nhà nước đều thuộc khoản 2".
- ✅ **Đúng**: khoản 2 là danh sách liệt kê **đóng**; không được suy rộng.
- ✅ **Đúng**: doanh nghiệp tư nhân tự chọn thể thức NĐ30 **không** làm cho biên bản HĐQT của họ trở thành văn bản hành chính thuộc phạm vi điều chỉnh bắt buộc của NĐ30.

### 2.3 Cách gọi tên trong tài liệu và trong DOCX

| Tình huống | Cách ghi được phép | Cách ghi bị cấm |
|---|---|---|
| Đơn vị thuộc mức A | "Theo Nghị định 30/2020/NĐ-CP" | — |
| Đơn vị thuộc mức B | "Căn cứ Nghị định 30/2020/NĐ-CP và quy chế nội bộ" | "Bắt buộc theo NĐ30" khi chưa có quy chế |
| Đơn vị thuộc mức C, tự chọn | "Thể thức tham chiếu Nghị định 30/2020/NĐ-CP theo quy chế nội bộ" | "Đúng thể thức NĐ30", "Tuân thủ NĐ30" |
| Chưa xác định loại hình | "Bản nháp — thể thức tham chiếu" | Bất kỳ khẳng định tuân thủ nào |

> **Chưa xác định loại hình tổ chức ⇒ mọi văn bản xuất ra chỉ được ghi "bản nháp" (xem `docs/output_quality_gate.md`).**

---

## 3. Luật Doanh nghiệp 2020 — Điều 157: điều kiện họp và thông qua nghị quyết

**Trạng thái: Verified (13/12/2026)** — chủ dự án đã đối chiếu trực tiếp 8 yêu cầu `ART157_*` với **Điều 157 khoản 8–12, Văn bản hợp nhất 67/VBHN-VPQH ngày 15/08/2025** trên Công báo. Nội dung bảng 3.1 là bản ghi của lần đối chiếu đó.

> Ghi chú phạm vi: Verified ở đây nghĩa là *nội dung 8 yêu cầu đã khớp nguyên văn*. Không có nghĩa toàn bộ Điều 157 đã được kiểm tra — khoản 3–7 (thẩm quyền triệu tập, thông báo họp, thời hạn thông báo) vẫn thuộc phần con người rà soát (xem mục 5.2).

Điều 157 quy định **điều kiện để cuộc họp và nghị quyết có hiệu lực**, tách biệt hoàn toàn với Điều 158 (nội dung biên bản). Đây là hai câu hỏi khác nhau:

- Điều 157 → *Cuộc họp/nghị quyết có đủ điều kiện theo luật không?*
- Điều 158 → *Biên bản có ghi đủ nội dung luật yêu cầu không?*

### 3.1 Các yêu cầu cần ghi nhận

| Mã | Yêu cầu | Nội dung | Nguồn dữ liệu thực tế |
|---|---|---|---|
| `ART157_QUORUM_1` | Quorum lần triệu tập thứ nhất | Ít nhất **3/4 tổng số thành viên HĐQT** dự họp | Điểm danh / tài liệu họp — **không suy ra từ audio** |
| `ART157_RECONVENE` | Triệu tập lần thứ hai | Khi lần 1 không đủ quorum: triệu tập lần 2 trong **07 ngày** kể từ ngày dự định họp lần 1, trừ khi Điều lệ quy định thời hạn khác ngắn hơn | Thông báo họp lần 1 và lần 2 — tài liệu |
| `ART157_QUORUM_2` | Quorum lần thứ hai | **Hơn 1/2 tổng số thành viên HĐQT** dự họp | Điểm danh — tài liệu |
| `ART157_ATTEND_METHOD` | Hình thức tham dự được công nhận | (a) trực tiếp; (b) ủy quyền cho người khác dự và biểu quyết; (c) hội nghị trực tuyến / bỏ phiếu điện tử / hình thức điện tử khác; (d) gửi phiếu biểu quyết qua thư, fax, thư điện tử; (đ) phương tiện khác theo Điều lệ | Điểm danh + tài liệu |
| `ART157_BALLOT_MAIL` | Điều kiện phiếu gửi qua thư | Phiếu trong phong bì dán kín, đến Chủ tịch HĐQT **chậm nhất 01 giờ** trước khai mạc; mở trước sự chứng kiến của người dự họp | Biên bản kiểm phiếu — tài liệu |
| `ART157_AUTH` | Điều kiện ủy quyền | Thành viên được ủy quyền cho người khác dự họp và biểu quyết **nếu được đa số thành viên HĐQT chấp thuận** | Văn bản ủy quyền + biên bản chấp thuận — tài liệu |
| `ART157_VOTE_THRESHOLD` | Tỷ lệ thông qua mặc định | Đa số **thành viên dự họp** tán thành, **trừ khi Điều lệ quy định tỷ lệ cao hơn** | Kết quả biểu quyết + Điều lệ |
| `ART157_TIE_BREAK` | Phiếu ngang nhau | Quyết định cuối cùng thuộc về phía có ý kiến của **Chủ tịch HĐQT** | Biên bản kiểm phiếu / ghi nhận tại cuộc họp |

### 3.2 Hệ quả thiết kế (bắt buộc)

1. **"Đa số thành viên dự họp" ≠ "đa số tổng số thành viên HĐQT".** Mẫu số (`voting_denominator`) phải ghi rõ là *số thành viên dự họp có quyền biểu quyết*, không mặc định bằng tổng số thành viên.
2. **Điều lệ công ty có thể đặt tỷ lệ cao hơn.** Không được mặc định áp dụng tỷ lệ luật nếu chưa đọc Điều lệ.
3. **Thời hạn triệu tập lần 2 là dữ liệu riêng**, không suy ra chỉ từ `meeting_call_number = 2`. Phải lưu `first_call_date` và `second_call_deadline` (07 ngày kể từ ngày dự định họp lần 1, hoặc thời hạn ngắn hơn theo Điều lệ). Thiếu ngày → `missing`, không tự tính.
4. Đa số các dữ kiện trên **không thể lấy từ audio**: tổng số thành viên HĐQT, số lần triệu tập, ngày triệu tập, văn bản ủy quyền, Điều lệ, biên bản kiểm phiếu. Thiếu → `[CẦN XÁC MINH]`, **không suy luận từ lời nói trong cuộc họp**.

---

## 4. Luật Doanh nghiệp 2020 — Điều 158: nội dung tối thiểu của biên bản

**Trạng thái: Claimed** — nội dung khoản 1 đối chiếu qua nguồn thứ cấp; các khoản 2, 4, 5 do chủ dự án nêu ngày 13/12/2026 (nguồn vanban.org), **chưa đối chiếu nguyên văn Công báo**. Ghi nhận để thiết kế dữ liệu, không dùng làm căn cứ kết luận pháp lý.

### 4.1 Nội dung tối thiểu (khoản 1)

Biên bản phải lập bằng tiếng Việt (có thể thêm tiếng nước ngoài; nếu khác nhau thì bản tiếng Việt được áp dụng); có thể ghi âm/ghi hình/lưu điện tử. Nội dung chủ yếu:

| Mã | Nội dung | Ghi chú triển khai |
|---|---|---|
| `ART158_ID` | Tên, địa chỉ trụ sở chính, mã số doanh nghiệp | Từ tài liệu/nhập tay — không lấy từ audio |
| `ART158_TIME_PLACE` | Thời gian, địa điểm họp | Audio chỉ hỗ trợ giờ; địa điểm thường từ tài liệu |
| `ART158_PURPOSE_AGENDA` | Mục đích, chương trình và nội dung họp | Từ tài liệu họp |
| `ART158_ATTENDEES` | Họ tên từng thành viên dự họp hoặc người được ủy quyền dự họp và **cách thức dự họp**; họ tên thành viên không dự họp và **lý do** | Đối chiếu roster; không gán người nói |
| `ART158_ISSUES` | Vấn đề được thảo luận và biểu quyết | Từ audio/tài liệu, có timestamp |
| `ART158_OPINIONS` | Tóm tắt phát biểu ý kiến của **từng thành viên dự họp theo trình tự diễn biến** | Bắt buộc giữ thứ tự thời gian |
| `ART158_VOTES` | Kết quả biểu quyết ghi rõ **thành viên tán thành, không tán thành, không có ý kiến** | Theo tên người (mục 6.3), không chỉ con số |
| `ART158_RESOLUTIONS` | Vấn đề đã được thông qua và **tỷ lệ biểu quyết thông qua tương ứng** | Chỉ khi có bằng chứng |
| `ART158_SIGNS` | Họ tên, chữ ký chủ tọa và người ghi biên bản | Không sinh ảnh chữ ký; ngoại lệ từ chối ký → mục 4.2, chỉ chuyển thủ công |

### 4.2 Ngoại lệ chữ ký (khoản 2)

Khi chủ tọa và/hoặc người ghi biên bản **từ chối ký**, luật có cơ chế ngoại lệ: biên bản vẫn có thể có hiệu lực nếu **các thành viên HĐQT khác tham dự đồng ý và ký**, đồng thời biên bản đáp ứng các điều kiện nội dung tương ứng (Claimed — phải đối chiếu nguyên văn trước khi dùng).

Hệ thống **không được tự động áp dụng ngoại lệ này**:

- **Nhận diện** dấu hiệu từ chối ký (từ tài liệu/nhập tay) và gắn cờ `signature_exception_detected = true`.
- **Không** tự kết luận biên bản hợp lệ, **không** sinh/điền chữ ký, **không** tự xóa trường chữ ký chủ tọa/người ghi biên bản.
- Chuyển hồ sơ sang **kiểm tra thủ công**, luôn kèm `requires_human_legal_review = true`; báo cáo rà soát phải ghi ai kiểm tra và ngày kiểm tra.

### 4.3 Lưu trữ (khoản 4)

Biên bản và tài liệu sử dụng trong cuộc họp phải được lưu giữ tại **trụ sở chính của công ty**. Trường ghi nhận: `retention_location` (nguồn `document`/`manual`); không suy ra từ audio.

### 4.4 Song ngữ (khoản 5)

Khi lập biên bản song ngữ, **hai bản có hiệu lực như nhau**; nếu nội dung khác nhau thì **bản tiếng Việt được áp dụng**. Trường ghi nhận: `document_languages[]` và `prevailing_language` (mặc định `vi` khi có bản tiếng Việt). Không tự dịch, không tự coi bản dịch là bản chính.

---

## 5. Lớp kiểm tra `MeetingEvidenceChecker` (khái niệm — chưa code)

> **Tên cũ `MeetingValidityValidator` đã bị bỏ.** Tên đó dễ khiến người đọc hiểu rằng phần mềm có thể *chứng nhận* cuộc họp hợp lệ. Tên chính thức: **`MeetingEvidenceChecker`** (phương án thay thế: `QuorumAndVotingChecker`).

### 5.1 Mục đích

Tách biệt hai việc:

- **Ghi nhận** (extraction): cuộc họp đã nói/giao gì.
- **Đối chiếu bằng chứng** (checking): dữ liệu hiện có cho thấy gì về quorum/ủy quyền/tỷ lệ — *không* phải kết luận hợp lệ.

### 5.2 Nguyên tắc bất khả xâm phạm

1. Checker **không bao giờ** tuyên bố "cuộc họp hợp lệ" hay "nghị quyết hợp lệ".
2. Checker **chỉ** trả về: (a) dữ liệu nào có/thiếu; (b) phép tính tỷ lệ trên **dữ liệu đã khai báo**; (c) danh sách điểm cần con người kiểm tra pháp lý.
3. Mọi kết luận của checker luôn kèm `requires_human_legal_review = true`.
4. Không suy ra dữ kiện pháp lý từ ngôn ngữ hội thoại ("mọi người nhất trí nhé" ≠ kết quả biểu quyết).
5. Không điền mặc định 0 / 100% / "toàn bộ tán thành".
6. **Kiểm tra khoản 8–12 Điều 157 không đồng nghĩa kiểm tra toàn bộ tính hợp lệ.** Các nội dung sau vẫn **do con người rà soát**, không được checker kết luận thay: thẩm quyền triệu tập, thủ tục và thời hạn thông báo họp (khoản 3–7), Điều lệ công ty, văn bản ủy quyền và tài liệu chứng minh liên quan.

### 5.3 Đầu vào → đầu ra

**Đầu vào** (mỗi giá trị có `value`, `source_type` ∈ `transcript|document|manual|unknown`, `source_ref`, `verification_status` ∈ `stated|derived|unverified|missing`):

`total_board_members`, `meeting_call_number`, `first_call_date`, `second_call_deadline`, `attending_board_members`, `attendance_records[]`, `authorization_records[]`, `authorization_approval`, `charter_voting_threshold`, `vote_items[]`, `voting_denominator`, `chair_identity`.

Mỗi `vote_items[]` gồm: `issue`, `members_for[]`, `members_against[]`, `members_abstain[]`, `voting_denominator`, `evidence[]`.

- **Danh sách tên là dữ liệu gốc**; số phiếu (`votes_for`, `votes_against`, `votes_abstain`) chỉ được **tính dẫn xuất** từ các danh sách này và không được thay thế chúng.
- Danh sách phải lấy từ **phiếu biểu quyết** hoặc nguồn xác nhận đáng tin cậy. **Không** suy tên thành viên từ nhận dạng giọng nói (`speaker_1`, `speaker_2`).
- Mỗi bản ghi biểu quyết phải giữ `evidence[]` (timestamp transcript hoặc tham chiếu biên bản kiểm phiếu).

**Đầu ra** (mỗi yêu cầu một dòng):

```json
{
  "requirement_id": "ART157_QUORUM_1",
  "status": "satisfied_by_declared_data | not_satisfied_by_declared_data | insufficient_data | not_applicable",
  "computed": {"attending": 4, "total": 4, "ratio": 1.0, "threshold": 0.75},
  "missing_inputs": [],
  "message_vi": "Theo dữ liệu khai báo: 4/4 thành viên dự họp.",
  "evidence_refs": ["document:bieu_mau_diem_danh#row3"],
  "requires_human_legal_review": true
}
```

`status` **không** phải `valid`/`invalid`. `satisfied_by_declared_data` chỉ nói phép tính trên số liệu khai báo đạt ngưỡng, **không** nói cuộc họp hợp lệ (còn phụ thuộc thẩm quyền triệu tập, thông báo họp, Điều lệ, trình tự...).

### 5.4 Quan hệ với `bienban/validation.py` hiện có

`validation.py` hiện chỉ kiểm tra **cấu trúc/truy vết** (thiếu số văn bản, thiếu timestamp, roster mismatch). `MeetingEvidenceChecker` là **lớp thứ hai, độc lập**, không thay thế lớp cấu trúc. Không sửa code trong bước này.

---

## 6. Trường dữ liệu đề xuất (mở rộng schema)

Phân loại nguồn: `transcript` (audio) / `document` / `manual` / `missing`.

### 6.1 Nhóm định danh & cuộc họp (Điều 158)

| Trường | Nguồn thường gặp | Ghi chú |
|---|---|---|
| `company_name` | document/manual | Không lấy từ audio nếu không nói rõ |
| `company_address` | document/manual | |
| `enterprise_id` | document/manual | MST/mã số doanh nghiệp |
| `meeting_date`, `time_start`, `time_end` | transcript/document | Audio hỗ trợ giờ |
| `location` | document/manual | |
| `purpose`, `agenda[]` | document/manual | |
| `meeting_format` | document/manual | trực tiếp / trực tuyến / hỗn hợp |
| `doc_number` | manual | Số biên bản — **không bịa** |

### 6.2 Nhóm tham dự (Điều 158 + Điều 157)

| Trường | Nguồn | Ghi chú |
|---|---|---|
| `participants[]` (`name`, `title`, `role`, `attendance`, `attendance_method`, `authorized_for`, `source`) | roster + document | `attendance` ∈ `present/authorized/absent/unknown` |
| `absent_members[]` (`name`, `reason`, `source`) | document/manual | Không suy đoán |
| `total_board_members` | document/manual | **Không** lấy bằng số người có mặt |
| `meeting_call_number` | document/manual | 1 hoặc 2 |
| `second_call_deadline` | derived (từ `first_call_date` + 07 ngày, hoặc thời hạn ngắn hơn theo Điều lệ) | Dữ liệu riêng, **không** suy từ `meeting_call_number`; thiếu ngày gốc → `missing` |
| `attending_board_members` | document | Đếm từ điểm danh, không đếm từ giọng nói |
| `quorum_requirement` | derived (từ luật + `meeting_call_number`) | Ghi rõ 3/4 hay >1/2 |
| `authorization_approval` | document | Đa số thành viên chấp thuận? |

### 6.3 Nhóm biểu quyết (Điều 157 + Điều 158)

| Trường | Nguồn | Ghi chú |
|---|---|---|
| `vote_items[]` (`issue`, `members_for[]`, `members_against[]`, `members_abstain[]`, `evidence[]`) | document/transcript | Mỗi danh sách là **tên thành viên**, lưu riêng từng người |
| `votes_for`, `votes_against`, `votes_abstain` | **derived** | Chỉ là số đếm suy ra từ các danh sách trên; **không** lưu thay cho danh sách |
| `voting_denominator` | document/derived | Số thành viên dự họp có quyền biểu quyết |
| `charter_voting_threshold` | document | Từ Điều lệ; `missing` nếu chưa có |
| `approval_ratio` | derived | Chỉ tính khi có tử số và mẫu số |
| `voting_evidence` | transcript/document | Timestamp hoặc biên bản kiểm phiếu; tương đương `vote_items[].evidence[]` |
| `resolutions[]` (`content`, `vote_item_ref`, `approval_ratio`, `status`) | derived | Chỉ `stated` khi có bằng chứng rõ |

> **Không suy tên thành viên từ audio.** Nếu transcript chỉ có "mọi người đồng ý" mà không nêu vấn đề biểu quyết hoặc không có phiếu/biên bản kiểm phiếu → `members_for/against/abstain = []`, `status = needs_verification`; không điền tên, không điền 0.

### 6.4 Nhóm ký & trạng thái

| Trường | Nguồn | Ghi chú |
|---|---|---|
| `chair_signature_name/title` | roster/document | |
| `minute_taker_signature_name/title` | roster/document | |
| `chair_signature_status`, `minute_taker_signature_status` | document/manual | `signed / refused / unknown` — không suy từ audio |
| `signature_exception_detected` | document/manual | `true` ⇒ chỉ chuyển **kiểm tra thủ công**; không tự áp dụng ngoại lệ khoản 2 (mục 4.2) |
| `retention_location` | document/manual | Nơi lưu biên bản + tài liệu họp; luật yêu cầu trụ sở chính (mục 4.3) |
| `document_languages[]`, `prevailing_language` | document/manual | Song ngữ: hai bản hiệu lực như nhau, khác biệt thì bản tiếng Việt áp dụng (mục 4.4) |
| `document_status` | hệ thống | `draft / reviewed / final` — xem `docs/output_quality_gate.md` |

---

## 7. Quy tắc chống bịa (áp dụng cho cả 3 loại văn bản)

- Không tạo tỷ lệ biểu quyết, số phiếu, danh sách vắng mặt, lý do vắng mặt, ủy quyền, số lần triệu tập.
- Không suy tên thành viên tán thành/không tán thành/không ý kiến từ nhận dạng giọng nói; chỉ lấy từ phiếu biểu quyết hoặc nguồn xác nhận. Số phiếu chỉ là dẫn xuất từ danh sách tên.
- Không biến "thảo luận/đề xuất" thành "đã thông qua".
- Không biến "mọi người đồng ý" thành kết quả biểu quyết có số phiếu.
- Mọi "thông qua/quyết định/tỷ lệ" phải có bằng chứng: timestamp transcript hoặc tài liệu nguồn, ghi rõ loại nguồn.
- Không ghi "hợp lệ"/"đúng luật" trong bất kỳ DOCX do hệ thống sinh ra khi chưa có người có thẩm quyền xác nhận.
- Trường định danh (tên công ty, địa chỉ, MST, số biên bản) chỉ điền từ nguồn `document`/`manual` đã xác nhận.

---

## 8. Câu hỏi còn mở (chặn chốt mẫu)

1. Tổ chức là **CTCP tư nhân / DNNN / tổ chức khác**? Có quy chế nội bộ áp dụng NĐ30 không?
2. Có **mẫu biên bản HĐQT đã phê duyệt** (bản ẩn thông tin nhạy cảm)?
3. **Điều lệ công ty** quy định tỷ lệ thông qua nào? (cao hơn luật hay không)
4. Cuộc họp 07/12/2026 là **triệu tập lần 1 hay lần 2**? Tổng số thành viên HĐQT?
5. Có **biểu quyết chính thức** không? Ai tán thành/không tán thành/không ý kiến? Có biên bản kiểm phiếu?
6. Có thành viên **vắng mặt / ủy quyền** không? Văn bản ủy quyền và chấp thuận?
7. Thông tin cố định: tên công ty, địa chỉ trụ sở, mã số doanh nghiệp, số biên bản.
8. Có trường hợp **chủ tọa/người ghi biên bản từ chối ký** hoặc lập **biên bản song ngữ** không? (Nếu có → kiểm tra thủ công theo mục 4.2/4.4, không tự xử lý.)
