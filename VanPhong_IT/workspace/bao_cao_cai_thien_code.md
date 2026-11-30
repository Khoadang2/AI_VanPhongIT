# Tổng hợp Đề xuất Cải thiện Mã nguồn VanPhong_IT

Báo cáo này tổng hợp các ý kiến đánh giá từ Kiến trúc sư hệ thống, Code Reviewer và Chuyên gia Bảo mật nhằm tối ưu hóa hiệu suất, khả năng mở rộng và độ an toàn của hệ thống Văn Phòng IT ảo.

---

## 1. Cải thiện về Bảo mật (Ưu tiên cao)

Các vấn đề bảo mật cần được xử lý ngay để tránh rủi ro xâm nhập hệ thống:

*   **Chống Path Traversal:** Cần chuẩn hóa toàn bộ đường dẫn file trong `fs_tools.py` bằng cách sử dụng `.resolve()` và kiểm tra `.relative_to(ROOT)`. Tuyệt đối không cho phép dùng `../` để truy cập tệp tin ngoài phạm vi dự án.
*   **Kiểm soát thực thi lệnh (`run_command`):**
    *   Xây dựng **Whitelist** các lệnh được phép chạy (ví dụ: `ls`, `git`, `npm test`, `python`).
    *   Chặn các ký tự điều hướng lệnh nguy hiểm như `&&`, `;`, `|`, `>`.
    *   Bổ sung **Blacklist** các lệnh hủy diệt (`rm -rf`, `drop database`).
*   **Phòng chống Prompt Injection gián tiếp:** Sanitize (làm sạch) nội dung từ các file đính kèm trong thư mục `uploads/`. Nên bọc nội dung dữ liệu khách hàng trong các thẻ định dạng rõ ràng (ví dụ: `<data>...</data>`) để LLM phân biệt được đâu là dữ liệu, đâu là lệnh điều khiển.

## 2. Tối ưu hóa Logic và Xử lý dữ liệu

Nâng cao tính bền bỉ (robustness) của hệ thống khi tương tác với LLM:

*   **Xử lý JSON chuyên sâu:** Thay thế cơ chế dùng Regex đơn giản trong `orchestrator.py` bằng các phương pháp bóc tách JSON mạnh mẽ hơn (ví dụ: dùng thư viện `pydantic` để validate cấu trúc hoặc xử lý lỗi parse JSON tốt hơn khi LLM trả về thừa ký tự markdown).
*   **Hệ thống Logging:** Thay thế các lệnh `print` hoặc `except Exception` chung chung bằng module `logging` chuẩn của Python. Ghi log chi tiết (bao gồm cả traceback) vào thư mục `workspace/logs/` để thuận tiện cho việc debug.
*   **Quản lý cấu hình:** Chuyển các tham số cấu hình (timeout, đường dẫn, API key) từ biến môi trường rải rác sang một file `config.py` tập trung (sử dụng Pydantic `BaseSettings`).

## 3. Tái cấu trúc (Refactoring) và Mở rộng

Cải thiện khả năng bảo trì mã nguồn khi dự án lớn mạnh:

*   **Tách dữ liệu Agent:** Chuyển định nghĩa agent, từ khóa (`KEYWORDS`), và system prompt từ `agents.py` sang một file cấu hình độc lập (`agents_config.json` hoặc YAML). Điều này giúp cập nhật nhân sự "ảo" mà không cần can thiệp vào logic code.
*   **Module hóa Orchestrator:** Chia nhỏ file `orchestrator.py` (hiện đang chứa quá nhiều logic) thành các module con trong thư mục `orchestrator/`:
    *   `planner.py`: Chuyên trách lập kế hoạch.
    *   `meeting.py`: Quản lý hội ý nhóm.
    *   `runner.py`: Quản lý thực thi nhiệm vụ.

---

## 4. Kế hoạch thực hiện (Phân công nhiệm vụ)

| Thành viên | Nhiệm vụ chính |
| :--- | :--- |
| **Dũng (Backend)** | Sửa `fs_tools.py` (Bảo mật file/lệnh), Tích hợp `logging`, và Cải thiện parse JSON. |
| **Phúc (Database/Dev)** | Tách cấu hình agent sang file JSON, Xây dựng module `config.py`. |
| **Thảo (Technical Writer)** | Cập nhật README, hướng dẫn thiết lập biến môi trường và tài liệu hóa các quyền hạn agent. |
| **Bảo (Security)** | Kiểm tra lại các bản vá bảo mật sau khi Dũng hoàn thành. |

---
*Báo cáo được tổng hợp bởi Thảo (Technical Writer) dựa trên các đánh giá kỹ thuật của đội ngũ.*