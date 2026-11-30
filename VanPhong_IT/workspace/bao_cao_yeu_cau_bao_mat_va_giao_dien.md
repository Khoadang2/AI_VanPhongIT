# Báo cáo Phân tích Nghiệp vụ & Yêu cầu Chức năng: Agent Bảo mật & Mở rộng Giao diện Văn phòng IT 3D

## 1. User Story: Thêm Agent Bảo mật & Mở rộng Giao diện Văn phòng

### User Story 1: Thêm Agent Bảo mật (Security Engineer - Bảo) vào Văn phòng IT
* **Định danh:** US-SEC-01
* **Độ ưu tiên:** Cao (High)
* **Mô tả:** Là một Quản lý / Giám đốc văn phòng IT, tôi muốn hệ thống có thêm nhân sự an ninh mạng (Security Engineer tên Bảo) để chuyên trách rà soát mã nguồn, phòng chống tấn công từ hacker, đánh giá lỗ hổng và phân quyền bảo mật.
* **Tiêu chí chấp nhận (Acceptance Criteria):**
  1. Thêm agent `security` (Tên: Bảo, Chức danh: Security Engineer, Biểu tượng: 🔒) vào `agents.py` với prompt và mô tả công việc phù hợp.
  2. Bổ sung agent Bảo vào sơ đồ 3D trong `index.html` với bàn làm việc riêng và khu vực trực quan trong văn phòng.
  3. Cập nhật Orchestrator (`orchestrator.py`) và danh sách agent (`DANH_SACH_AGENTS.md`) để điều phối công việc an ninh mạng hiệu quả.

### User Story 2: Mở rộng Giao diện Văn phòng IT 3D rộng rãi hơn
* **Định danh:** US-UI-01
* **Độ ưu tiên:** Trung bình (Medium)
* **Mô tả:** Là người dùng theo dõi hoạt động văn phòng 3D, tôi muốn giao diện văn phòng được mở rộng rộng rãi hơn (tăng kích thước phòng, nới rộng khoảng cách bàn làm việc, các phòng ban như Giám đốc, Họp, Server, Lễ tân và Khu vực làm việc chung) để không bị chật chội và có thêm chỗ bố trí nhân sự mới (như Bảo).
* **Tiêu chí chấp nhận (Acceptance Criteria):**
  1. Mở rộng kích thước tòa nhà văn phòng và các phòng ban trong `index.html` (chiều rộng, chiều sâu và khoảng cách bố trí).
  2. Đảm bảo tất cả 13+ agents có đủ chỗ ngồi làm việc khoa học, không bị chồng đè lên nhau hay che khuất tầm nhìn 3D.
  3. Giữ nguyên các tính năng tương tác (xoay camera, zoom, xem bảng nhiệm vụ, xem log thao tác trực tiếp).

---

## 2. Giả định (Assumptions)
1. **Hạ tầng 3D:** Three.js hỗ trợ tạo dựng không gian linh hoạt bằng các tọa độ hình học (box, floor, walls) nên việc mở rộng diện tích văn phòng từ kích thước cũ lên kích thước lớn hơn hoàn toàn khả thi mà không làm giảm hiệu năng khung hình.
2. **Hệ thống Agent:** Agent `security` đã được định nghĩa sẵn trong từ điển `AGENTS` (tại `agents.py`) nhưng chưa được tích hợp đầy đủ vị trí hiển thị và phân công trong 3D của `index.html`.
3. **Phạm vi sửa đổi:** Các file mã nguồn cần cập nhật trực tiếp gồm `index.html` (mở rộng giao diện 3D và bố trí chỗ ngồi agent mới) và đồng bộ tài liệu liên quan.
