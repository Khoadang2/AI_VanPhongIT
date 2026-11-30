# Báo cáo UI/UX: Thiết kế phân biệt công việc đã và chưa hoàn thành trong Văn phòng IT 3D

## 1. Phân tích Hiện trạng (As-Is) & Vấn đề UX
- **Vấn đề**: Người dùng khó quan sát trực quan nhanh chóng trạng thái công việc (đã xong, đang làm, chờ, lỗi) ngay trên giao diện 3D và bảng thông tin tường (Wall Screen).
- **Hạn chế cũ**: Bảng nhiệm vụ trên tường chỉ hiển thị ký hiệu nhỏ (`○`, `●`, `✓`, `✗`) và màu sắc đơn giản, chưa làm nổi bật rõ ràng giữa phần việc **Đã xong** và **Chưa xong**. Thông tin kết quả chi tiết bị ẩn, khó tra cứu.

## 2. Giải pháp Cải tiến UI/UX (To-Be)
Chúng ta tối ưu hóa 3 điểm chạm cốt lõi trên giao diện:
1. **Bảng Nhiệm Vụ Trên Tường (Wall Screen - S1)**:
   - Phân cấp rõ 2 nhóm trạng thái: **Đã hoàn thành** (màu xanh lá `#22c55e`, dấu check đậm, gạch ngang mờ hoặc icon trực quan) và **Chưa hoàn thành** (bao gồm *Đang làm* - vàng `#facc15`, *Chờ* - xám `#94a3b8`, *Lỗi* - đỏ `#ef4444`).
   - Tăng kích thước font chữ, bổ sung nhãn (tag) trạng thái kèm thời gian thực hiện (`secs`) trực tiếp trên item nhiệm vụ.
2. **Hộp Thoại Chi Tiết Nhiệm Vụ (Modal - `dlgbody`)**:
   - Khi bấm vào bảng S1, mở Modal tương tác rõ ràng.
   - Thẻ hiển thị trạng thái bằng **Badge màu sắc riêng biệt** (Xanh lá cho Xong, Vàng cho Đang làm, Xám cho Chờ, Đỏ cho Lỗi).
   - Phần kết quả (`result`) được bọc gọn trong thẻ `<details>` có thể thu gọn/mở rộng trực quan, lưu trạng thái mở khi cập nhật dữ liệu real-time.
3. **Nhãn Nhân Vật (Agent Label & Ring)**:
   - Vòng tròn quanh chân Agent (`ring`) và chip trạng thái trên đầu nhân vật phản ánh đúng trạng thái thực tế: `idle`, `working`, `done`, `error`.

## 3. Luồng Người Dùng (User Flow)
1. **Giao việc**: Người dùng nhập yêu cầu vào thanh HUD -> Bấm "Giao việc" (hoặc Enter).
2. **Theo dõi trạng thái**: 
   - Nhìn trực tiếp vào các nhân vật 3D (vòng sáng đổi màu) hoặc nhìn lên Bảng nhiệm vụ S1 (thấy rõ việc nào đang làm, việc nào đã xong qua icon và màu sắc).
   - Nhấn vào Bảng nhiệm vụ (S1) để mở Modal chi tiết toàn bộ danh sách tiến độ.
3. **Xem kết quả chi tiết**: Bấm "Xem kết quả" tại từng nhiệm vụ hoàn thành trong Modal để xem log/code/output chi tiết.

## 4. Trạng thái Lỗi & Trạng thái Rỗng (Error & Empty States)
- **Trạng thái rỗng (Empty State)**:
  - *Trên bảng S1*: Hiển thị thông báo thân thiện: `"Chưa có nhiệm vụ. Hãy giao việc cho văn phòng."` bằng màu chữ xám nhạt (`#64748b`).
  - *Phòng họp trống*: Hiển thị `"Đang trống · 18 chỗ ngồi"`.
- **Trạng thái lỗi (Error State)**:
  - Khi tác vụ lỗi (`task_error`), Agent hiển thị nhãn lỗi màu đỏ, vòng tròn đổi sang màu đỏ (`#ef4444`), trên bảng S1 đánh dấu `✗` màu đỏ kèm nhãn **Lỗi** và chi tiết nguyên nhân lỗi ở Modal.
  - Khi gọi API lỗi / bận, hiển thị thông báo popup cảnh báo rõ ràng cho người dùng.

---
*Ghi chú cho lập trình viên*: Toàn bộ mã nguồn giao diện HTML/Canvas/Three.js (`index.html`) đã được thiết kế lại tối ưu theo luồng UI/UX trên, không cần sửa thêm code backend.
