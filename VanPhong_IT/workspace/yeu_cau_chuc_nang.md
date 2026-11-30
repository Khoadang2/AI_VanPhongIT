# Yêu cầu chức năng: Hệ thống An ninh mạng & Mở rộng Văn phòng

## 1. User Stories
- **US1 (Bảo mật):** Là Quản trị viên, tôi muốn có một CyberSecurity Agent để tự động quét và chặn các hành vi tấn công từ Hacker, giúp hệ thống văn phòng an toàn.
- **US2 (Giao diện):** Là Người dùng, tôi muốn không gian làm việc (UI) rộng rãi hơn để dễ dàng quản lý và bố trí nhiều Agent cùng lúc.

## 2. Tiêu chí chấp nhận (Acceptance Criteria)
- **AC1:** Thêm mới `SecurityAgent` vào hệ thống với khả năng log và cảnh báo tấn công.
- **AC2:** Điều chỉnh CSS của `index.html` để mở rộng vùng hiển thị khu vực làm việc (tăng chiều rộng container/bố cục).

## 3. Giả định
- Hệ thống hỗ trợ tích hợp thêm Agent vào `agents.py` và `orchestrator.py`.
- Việc mở rộng giao diện không làm ảnh hưởng đến tính tương thích trên thiết bị di động (nếu có).
