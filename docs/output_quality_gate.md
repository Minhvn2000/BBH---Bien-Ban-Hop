# Cổng chất lượng đầu ra — Draft / Reviewed / Final

> Mục đích: không bao giờ để một bản nháp còn `[CẦN XÁC MINH]` bị trình bày như văn bản đã hoàn thành.
> Áp dụng cho mọi đầu ra: DOCX, báo cáo kiểm tra, transcript đã biên tập, JSON trích xuất.

## 1. Ba trạng thái

| Trạng thái | Nhãn hiển thị | Được phép chứa `[CẦN XÁC MINH]` | Dùng chính thức | Ai được chuyển sang |
|---|---|---|---|---|
| `draft` | **BẢN NHÁP — KHÔNG DÙNG CHÍNH THỨC** | Có | Không | Người soạn → `reviewed` |
| `reviewed` | **BẢN ĐÃ RÀ SOÁT — CHỜ PHÊ DUYỆT** | Không còn placeholder **và** đã được người có trách nhiệm xác nhận từng nhóm trường (xem 2.1) | Không | Người có thẩm quyền → `final` |
| `final` | (không gắn nhãn cảnh báo) | Không | Có | — |

## 2. Điều kiện chuyển trạng thái

### draft → reviewed

> **Không còn `[CẦN XÁC MINH]` là điều kiện cần, không phải điều kiện đủ.** Một bản không còn placeholder nhưng vẫn có thông tin chưa được kiểm chứng thì **chưa được** chuyển sang `reviewed`.

- [ ] **Các trường bắt buộc đã được người có trách nhiệm đối chiếu** (không chỉ người soạn): định danh công ty, thời gian/địa điểm, thành phần dự họp/vắng/ủy quyền/cách thức dự họp, nội dung thảo luận, kết quả biểu quyết, kết luận/nhiệm vụ.
- [ ] **Quyết định và biểu quyết có bằng chứng**: mỗi kết luận/nhiệm vụ/quyết định/biểu quyết có timestamp transcript hoặc tài liệu nguồn; `vote_items[]` có `members_for/members_against/members_abstain` + `evidence[]`; số phiếu chỉ là dẫn xuất.
- [ ] **Thông tin từ tài liệu ngoài audio đã được xác nhận**: tên/địa chỉ/MST, tổng số thành viên HĐQT, số lần triệu tập + `second_call_deadline`, Điều lệ/tỷ lệ thông qua, ủy quyền + chấp thuận, biên bản kiểm phiếu.
- [ ] **Trường không áp dụng được ghi nhận rõ ràng**: ghi "không áp dụng" + lý do; không bỏ trống.
- [ ] **Có người rà soát và thời điểm rà soát**: họ tên, vai trò, ngày/giờ.
- [ ] Không còn `[CẦN XÁC MINH]` trong phần nội dung chính.
- [ ] Mọi tên người đã đối chiếu roster; người ngoài roster có ghi chú xác minh riêng.
- [ ] Nếu có dấu hiệu chủ tọa/người ghi biên bản từ chối ký (Điều 158 khoản 2) → đã gắn cờ và **chuyển kiểm tra thủ công**, không tự áp dụng ngoại lệ.
- [ ] Kết quả `validate_meeting_document()` không còn lỗi (chỉ là lớp cấu trúc, xem mục 5).
- [ ] Báo cáo rà soát được lưu kèm (xem mục 4).

### reviewed → final
- [ ] Có **xác nhận của người có trách nhiệm** (họ tên, chức vụ, ngày, hình thức xác nhận).
- [ ] Đã đối chiếu mẫu đơn vị đã phê duyệt (nếu đơn vị có mẫu).
- [ ] Đã chốt căn cứ pháp lý được ghi trên văn bản (xem `docs/Nghich_dinh_30_spec.md` mục 2.3).
- [ ] Nếu có ngoại lệ chữ ký: đã có kết luận của người có thẩm quyền, không do hệ thống tự kết luận.
- [ ] Không còn cảnh báo pháp lý chưa xử lý.

### Cấm
- Không được nhảy `draft` → `final`.
- Hệ thống **không tự** gán `final` trong bất kỳ trường hợp nào.
- Không đổi nhãn trạng thái bằng cách sửa tay file DOCX; trạng thái phải được ghi trong metadata/JSON nguồn.
- Không xóa nhãn cảnh báo của bản nháp để "cho đẹp".

## 3. Biểu hiện bắt buộc trên DOCX

| Trạng thái | Đầu trang | Tên file | Footer |
|---|---|---|---|
| `draft` | Dòng chữ "BẢN NHÁP — KHÔNG DÙNG CHÍNH THỨC" | `*_draft.docx` | `Trạng thái: draft — <ngày>` |
| `reviewed` | Dòng chữ "BẢN ĐÃ RÀ SOÁT — CHỜ PHÊ DUYỆT" | `*_reviewed.docx` | `Trạng thái: reviewed — <ngày>` |
| `final` | (không có) | `*_final.docx` | `Trạng thái: final — <ngày> — người duyệt: <họ tên>` |

## 4. Báo cáo rà soát đi kèm

Mỗi lần chuyển trạng thái phải sinh một báo cáo (text/Markdown) gồm:

1. Trạng thái trước → sau, thời điểm.
2. Danh sách trường bắt buộc **đã được người có trách nhiệm đối chiếu** và nguồn (`transcript` / `document` / `manual`).
3. Danh sách `[CẦN XÁC MINH]` đã xử lý, cách xử lý.
4. Danh sách trường **không áp dụng** và lý do.
5. Bằng chứng cho các kết luận/biểu quyết quan trọng (tham chiếu `vote_items[].evidence[]`, timestamp, biên bản kiểm phiếu).
6. Danh sách điểm cần kiểm tra pháp lý còn lại (từ `MeetingEvidenceChecker`); ghi rõ **không phải** kết luận cuộc họp hợp lệ.
7. Kết quả `validate_meeting_document()` (số lỗi = 0).
8. Người thực hiện rà soát (họ tên, vai trò) + thời điểm rà soát.
9. Cờ ngoại lệ chữ ký (nếu có) và trạng thái kiểm tra thủ công.

## 5. Quan hệ với code hiện tại

- `scripts/build_docx.py` hiện có `--allow-incomplete`: cho phép xuất khi còn lỗi kiểm tra.
  → Theo cổng này, đầu ra của `--allow-incomplete` **chỉ được coi là `draft`**.
- `bienban/validation.py` là lớp kiểm tra cấu trúc, không phải lớp phê duyệt.
- Chưa có code ghi trạng thái vào DOCX; đây là yêu cầu thiết kế, **chưa triển khai**.
