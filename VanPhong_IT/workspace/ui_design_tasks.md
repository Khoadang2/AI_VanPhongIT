# Thiết kế UI Phân biệt Công việc Hoàn thành và Chưa hoàn thành

## 1. Luồng Người dùng (User Flow)
- Người dùng giao việc thông qua ô nhập liệu.
- Các nhân viên (Agent) bắt đầu thực hiện.
- Người dùng bấm vào "Bảng Nhiệm Vụ" trên tường 3D hoặc nút "Báo cáo" để xem tiến độ.
- Trong bảng chi tiết, người dùng sẽ thấy hai khu vực riêng biệt: "Đang thực hiện" và "Đã hoàn thành".

## 2. Bố cục Màn hình (Screen Layout) - Dialog Nhiệm vụ
- **Tiêu đề**: BẢNG NHIỆM VỤ.
- **Khu vực 1: Công việc chưa xong (To-do / In Progress)**
  - Hiển thị các task có trạng thái `pending` hoặc `working`.
  - Màu sắc: Xanh dương nhạt hoặc Vàng.
  - Icon: ○ hoặc ●.
- **Khu vực 2: Công việc đã xong (Completed)**
  - Hiển thị các task có trạng thái `done` hoặc `error`.
  - Màu sắc: Xanh lá (cho done) hoặc Đỏ (cho error).
  - Icon: ✓ hoặc ✗.
  - Tự động thu gọn các kết quả chi tiết để tránh làm rối màn hình.

## 3. Thành phần Giao diện (UI Components)
- **Section Header**: Dòng chữ ngăn cách giữa hai nhóm việc (ví dụ: "SẮP TỚI & ĐANG LÀM", "ĐÃ HOÀN TẤT").
- **Task Item**: 
  - Tên nhân viên + Emoji.
  - Nội dung công việc.
  - Tag trạng thái (Chờ, Đang làm, Xong, Lỗi).
  - Thời gian thực hiện (nếu có).

## 4. Trạng thái Lỗi và Trạng thái Rỗng
- **Trạng thái rỗng**: Nếu không có task nào trong nhóm, hiển thị thông báo nhẹ (ví dụ: "Chưa có công việc nào hoàn thành").
- **Trạng thái lỗi**: Các task bị lỗi (`error`) vẫn được xếp vào nhóm "Đã kết thúc" nhưng được đánh dấu màu đỏ để người dùng chú ý.

## 5. Thay đổi kỹ thuật cần thực hiện
- Sửa hàm `renderDlg` trong `index.html` để lọc và nhóm `TASKS`.
- Thêm CSS để phân biệt các Section Header trong Dialog.
- Cập nhật hàm `drawBoards` (vẽ lên canvas 3D) để hiển thị danh sách có thứ tự ưu tiên (việc đang làm lên trước).

---
**Giao cho lập trình viên:**
- Chỉnh sửa `index.html`: Cập nhật logic `renderDlg` và `drawBoards`. Thêm CSS cho `.sec-hd`.
