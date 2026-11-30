# KẾ HOẠCH DỰ ÁN VĂN PHÒNG IT & PHÂN CÔNG CÔNG VIỆC

Dưới đây là kế hoạch chi tiết do Project Manager (Hùng) lập, chia theo giai đoạn kèm theo ước lượng thời gian, rủi ro và giải pháp giảm thiểu.

---

## I. Phân công công việc tổng quan theo vị trí

1. **Minh (Giám đốc):** Hoạch định chiến lược, duyệt ngân sách, quyết định ưu tiên tính năng và định hướng phát triển.
2. **Lan (Business Analyst):** Phân tích nghiệp vụ, làm rõ yêu cầu khách hàng, viết tài liệu User Story và Tiêu chí chấp nhận (Acceptance Criteria).
3. **Hùng (Project Manager - Tôi):** Lập kế hoạch tổng thể, theo dõi tiến độ, điều phối task giữa các lập trình viên, quản lý rủi ro và báo cáo.
4. **Khoa (Solution Architect):** Thiết kế kiến trúc hệ thống, chọn công nghệ, đảm bảo khả năng mở rộng và tích hợp giữa các module.
5. **Mai (UI/UX Designer):** Thiết kế giao diện trực quan, wireframe, tối ưu trải nghiệm người dùng trên môi trường văn phòng 3D (`index.html`).
6. **Tuấn (Frontend Developer):** Hiện thực hóa giao diện, xử lý logic phía client (HTML/CSS/JS/Three.js), tích hợp tính năng dán ảnh (`Ctrl+V`), phóng to bảng nhiệm vụ. *(Giao task: Hoàn thiện mượt mà hiệu ứng tương tác 3D và responsive)*.
7. **Dũng (Backend Developer):** Xây dựng API, xử lý nghiệp vụ server (`app.py`, `api_vp_files_backend.py`), kết nối lưu trữ file vào CSDL. *(Giao task: Tối ưu hóa API upload/download file base64 và kiểm soát lỗi)*.
8. **Phúc (Database Engineer):** Thiết kế schema SQL, quản lý bảng `VP_Files`, tối ưu chỉ mục và index, bảo mật dữ liệu. *(Giao task: Kiểm tra hiệu năng các câu truy vấn và cấu trúc bảng dữ liệu)*.
9. **Long (DevOps Engineer):** Quản lý hạ tầng, thiết lập CI/CD, Docker, cấu hình môi trường chạy ứng dụng. *(Giao task: Tự động hóa quá trình deploy và kiểm tra uptime server)*.
10. **Bảo (Security Engineer):** Đánh giá lỗ hổng bảo mật, kiểm tra quyền truy cập hệ thống file (chặn truy cập `.env`), rà soát mã nguồn. *(Giao task: Hoàn thiện rule kiểm soát an ninh tại `security_logic.py`)*.
11. **Hạnh (QA Tester):** Xây dựng bộ test case kiểm thử toàn diện, kiểm tra lỗi giao diện, test tính năng upload file và bảng điều khiển. *(Giao task: Thực hiện regression test toàn bộ hệ thống sau khi cập nhật giao diện)*.
12. **Quân (Code Reviewer):** Rà soát chất lượng mã nguồn (Clean Code), kiểm tra tuân thủ best practice, bảo mật và hiệu năng trước khi merge. *(Giao task: Review code các PR liên quan đến API backend và giao diện)*.
13. **Thảo (Technical Writer):** Viết tài liệu hướng dẫn sử dụng, ghi chú kỹ thuật, tổng hợp danh mục agent (`DANH_SACH_AGENTS.md`). *(Giao task: Cập nhật tài liệu hướng dẫn vận hành hệ thống cho người dùng cuối)*.

---

## II. Lập kế hoạch theo giai đoạn & Ước lượng thời gian

### Giai đoạn 1: Chuẩn bị & Kiến trúc (Sprint 1) - Thời gian: 2 ngày
* **Nội dung:** Định hình yêu cầu, thiết kế giao diện (Mai, Lan), thiết lập kiến trúc cơ bản (Khoa, Phúc).
* **Phân công chính:** Lan, Khoa, Mai, Minh.

### Giai đoạn 2: Phát triển tính năng cốt lõi (Sprint 2) - Thời gian: 3 ngày
* **Nội dung:** Xây dựng tính năng frontend tương tác 3D, dán ảnh (`Tuấn`), API backend lưu file (`Dũng`), phân quyền bảo mật (`Bảo`).
* **Phân công chính:** Tuấn, Dũng, Phúc, Bảo.

### Giai đoạn 3: Kiểm thử & Tối ưu hóa (Sprint 3) - Thời gian: 2 ngày
* **Nội dung:** QA test toàn diện (`Hạnh`), Code review (`Quân`), tối ưu token & dịch thuật (`Hùng`, `Thảo`), DevOps triển khai (`Long`).
* **Phân công chính:** Hạnh, Quân, Long, Thảo, Hùng.

---

## III. Rủi ro và Giải pháp giảm thiểu

1. **Rủi ro bảo mật tệp nhạy cảm (`.env`):**
   * *Mức độ:* Cao.
   * *Giải pháp:* Bảo (Security) và Dũng/Hùng kiểm soát chặt chẽ `fs_tools.py` và `orchestrator.py` để chặn tuyệt đối các agent đọc file cấu hình hệ thống.
2. **Xung đột mã nguồn khi nhiều lập trình viên cùng sửa Frontend (`index.html`):**
   * *Mức độ:* Trung bình.
   * *Giải pháp:* Tuấn phụ trách chính việc sửa `index.html`, Quân (Code Reviewer) kiểm tra kỹ trước khi tích hợp.
3. **Hiệu năng API khi xử lý file lớn (Base64/Binary):**
   * *Mức độ:* Trung bình.
   * *Giải pháp:* Dũng tối ưu hóa payload truyền tải, Phúc kiểm tra kiểu dữ liệu `VARBINARY` trong bảng `VP_Files`.
