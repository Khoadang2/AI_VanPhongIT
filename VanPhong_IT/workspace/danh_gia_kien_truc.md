# Đánh giá Cấu trúc Thư mục và Kiến trúc Hệ thống VanPhong_IT

## 1. Tổng quan Kiến trúc
Hệ thống **VanPhong_IT** được thiết kế dưới dạng một Multi-Agent Virtual Office (Văn phòng IT ảo), nơi các "nhân viên" (AI agents với các chuyên môn khác nhau như frontend, backend, database, devops, security,...) phối hợp với nhau để giải quyết yêu cầu từ người dùng.

### Các thành phần cốt lõi:
- **`orchestrator.py`**: Điều phối viên chính, quản lý luồng lập kế hoạch (`make_plan`), thực thi công việc (`run_task`), họp nhóm và tổng hợp kết quả.
- **`agents.py`**: Khai báo danh sách các agent, phân quyền (`can_write`), system prompt và chuyên môn.
- **`routing.py`**: Định tuyến nhiệm vụ, phân tích từ khóa để chọn agent phù hợp nhất, xử lý các trường hợp ngoại lệ/fallback.
- **`fs_tools.py`**: Cung cấp công cụ thao tác file an toàn cho các agent (đọc, ghi, sửa file, chạy lệnh terminal, v.v.).
- **`ledger.py`, `llm.py`, `server.py`, `events.py`**: Quản lý kết nối LLM (Gemini), lưu vết sự kiện, giao tiếp HTTP/WebSocket với frontend.
- **`index.html`**: Giao diện người dùng trực quan, hiển thị sơ đồ văn phòng và tiến độ công việc theo thời gian thực.

---

## 2. Điểm mạnh (Strengths)
1. **Phân quyền chặt chẽ (RBAC):** Hệ thống phân tách rõ ràng giữa các agent có quyền ghi/sửa file (`can_write = True`) và các agent chỉ đọc phân tích, bảo vệ mã nguồn cốt lõi.
2. **Cơ chế Bằng chứng Thật (`evidence` / `facts_block`):** Đối chiếu hành vi thực tế dựa trên log gọi công cụ (ví dụ kiểm tra xem agent có thực sự gọi `write_file`/`edit_file` hay không) thay vì chỉ tin vào lời văn bản của LLM.
3. **Cơ chế Retry thông minh (`RETRY_HINT`):** Nếu một agent cần ghi file nhưng không gọi công cụ, hệ thống sẽ tự động nhắc nhở và yêu cầu chạy lại.
4. **Bảo mật tuyệt đối file `.env`:** Đã tích hợp các lớp chặn truy cập/đọc file `.env` từ cấp độ `fs_tools.py` (`PROTECTED`) đến system prompt trong `orchestrator.py`.
5. **Giao diện trực quan:** Mô phỏng phòng họp, danh sách nhân vật sống động giúp người dùng dễ theo dõi trạng thái công việc.

---

## 3. Điểm cần cải thiện & Khuyến nghị (Areas for Improvement)

1. **Quản lý Cấu hình và Biến môi trường:**
   - Hiện tại các thông số như thời gian chờ (`OFFICE_GATHER_SECS`, `OFFICE_ALL_HANDS_SECS`) đọc trực tiếp qua `os.getenv`. Nên chuyển sang một module cấu hình chuyên dụng (ví dụ `config.py` dùng Pydantic `BaseSettings`) để validate kiểu dữ liệu ngay từ khi khởi động.

2. **Xử lý Lỗi và Fallback của LLM JSON:**
   - Trong `make_plan`, khi Gemini trả về JSON lỗi, hệ thống thử lại 1 lần và fallback sang `routing.fallback_plan`. Có thể cải thiện bằng cách bổ sung Pydantic model để parse và validate trực tiếp cấu trúc JSON trả về từ LLM (Structured Outputs).

3. **Kiểm soát Thực thi Lệnh (`run_command`):**
   - Các agent có quyền chạy lệnh terminal (`devops`, `sre`, `backend`). Cần bổ sung danh sách đen (blacklist) các lệnh nguy hiểm (như `rm -rf`, `drop database`, v.v.) trực tiếp tại `fs_tools.py` để tránh rủi ro khi LLM bịa ra hoặc bị prompt injection từ file đính kèm.

4. **Tổ chức Module Code:**
   - Khi dự án mở rộng, việc gom toàn bộ logic lập kế hoạch, định tuyến và thực thi vào các file lớn có thể khó bảo trì. Khuyến nghị tách nhỏ `orchestrator.py` thành thư mục `orchestrator/` gồm `planner.py`, `runner.py`, `meeting.py`.

---

## 4. Phân công Công việc cho Lập trình viên
- **Dũng (Backend Developer):** Bổ sung danh sách đen các lệnh terminal nguy hiểm vào `fs_tools.py` và tối ưu hóa việc validate JSON output bằng Pydantic trong `orchestrator.py`.
- **Thảo (Technical Writer):** Cập nhật tài liệu hướng dẫn cấu hình môi trường (`README.md`) và mô tả chi tiết quyền hạn của từng agent.
