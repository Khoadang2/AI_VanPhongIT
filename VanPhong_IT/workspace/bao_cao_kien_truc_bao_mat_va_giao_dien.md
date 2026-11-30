# Báo cáo Kiến trúc & Thiết kế Tích hợp Agent Bảo mật & Mở rộng Văn phòng IT 3D

**Solution Architect:** Khoa  
**Dự án:** Văn phòng IT 3D (`VanPhong_IT`)  

---

## 1. Mục tiêu kiến trúc
1. **Tích hợp Agent Bảo mật (Security Engineer - Bảo):** Đưa nhân sự an ninh mạng vào hệ thống để đánh giá lỗ hổng, rà soát mã nguồn, chống tấn công từ hacker và phân quyền bảo mật.
2. **Mở rộng Giao diện Văn phòng IT 3D:** Nới rộng không gian văn phòng (kích thước tòa nhà từ 40x18 lên 52x23), bố trí lại các phòng ban và bàn làm việc khoa học, đảm bảo không gian rộng rãi cho 13 agents hoạt động mà không bị chật chội hay chồng đè.

---

## 2. Giải pháp kỹ thuật & Công nghệ

### 2.1. Backend & Điều phối (`agents.py`, `orchestrator.py`)
* Agent `security` (`Bảo`, emoji `🔒`) đã có sẵn trong cấu trúc `AGENTS` với prompt chuyên gia an ninh mạng.
* Hệ thống `orchestrator.py` và `make_plan` tự động phân công công việc an ninh mạng / chống hacker cho Bảo khi có yêu cầu liên quan đến bảo mật, kiểm tra lỗ hổng hoặc cấu hình tường lửa.

### 2.2. Frontend 3D & Giao diện (`index.html`)
* **Mở rộng diện tích tòa nhà:** Cập nhật kích thước mặt bằng 3D từ `40 x 18` lên `52 x 23` đơn vị trong Three.js, giúp nới rộng khoảng cách giữa các khu vực làm việc.
* **Bố trí chỗ ngồi (Layout):** 
  * Định vị bàn làm việc và vị trí cho Agent Bảo (Security Engineer) cùng các nhân sự khác vào khu vực làm việc chung / phòng ban chuyên môn với tọa độ tối ưu.
  * Tối ưu hóa hệ thống vách ngăn kính, camera góc nhìn tổng quan và bảng hiển thị nhiệm vụ sống động.

---

## 3. Luồng dữ liệu tích hợp
1. **Nhận yêu cầu:** Người dùng nhập yêu cầu qua HUD (giao diện chat 3D) hoặc đính kèm tài liệu.
2. **Lên kế hoạch:** `orchestrator.py` gọi LLM để phân tách công việc và gọi agent phù hợp (bao gồm cả agent `security` khi cần kiểm tra bảo mật).
3. **Thực thi & Trực quan hóa:** 
   * Agent thực hiện nhiệm vụ, ghi log thao tác trực tiếp (`addAct`).
   * Nhân vật 3D trong `index.html` di chuyển đến vị trí nhận việc, thực hiện nhiệm vụ và báo cáo kết quả trực quan trên màn hình 3D.
