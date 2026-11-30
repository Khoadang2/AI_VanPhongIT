# HƯỚNG DẪN RA LỆNH NGẮN GỌN VÀ TIẾT KIỆM TOKEN CHO AI AGENT (TIẾNG VIỆT -> TIẾNG ANH)

*Người lập: Thảo (Technical Writer)*  
*Mục tiêu: Hướng dẫn người dùng chuyển đổi ý tưởng từ tiếng Việt sang tiếng Anh kỹ thuật (Technical English) giúp giảm 30-40% token, tăng tốc độ phản hồi và độ chính xác cho toàn bộ Agent trong dự án.*

---

## 1. TỔNG HỢP NHÂN SỰ (AGENT) TRONG DỰ ÁN
Hệ thống vận hành 13 Agent chuyên biệt:
1. **Minh (Giám đốc):** Đánh giá kinh doanh, định hướng.
2. **Lan (BA):** Phân tích nghiệp vụ, User Story.
3. **Hùng (PM):** Lập kế hoạch, chia task, tiến độ.
4. **Khoa (Architect):** Thiết kế kiến trúc, công nghệ.
5. **Mai (UI/UX):** Thiết kế giao diện, trải nghiệm.
6. **Tuấn (Frontend):** Lập trình giao diện web.
7. **Dũng (Backend):** Lập trình API & logic server.
8. **Phúc (Database):** Thiết kế CSDL & truy vấn.
9. **Long (DevOps):** Triển khai, Docker, CI/CD.
10. **Bảo (Security):** Đánh giá bảo mật, lỗ hổng.
11. **Hạnh (QA/Tester):** Viết test case, kiểm thử.
12. **Quân (Code Reviewer):** Đánh giá chất lượng code.
13. **Thảo (Technical Writer):** Viết tài liệu kỹ thuật & hướng dẫn.

---

## 2. BÍ QUYẾT RA LỆNH NHANH & TIẾT KIỆM TOKEN

Thay vì viết câu dài dòng bằng tiếng Việt (gây tốn tokens và làm LLM dễ hiểu sai ngữ cảnh), hãy dùng công thức **System Prompt + Micro-Prompt (Tiếng Anh kỹ thuật)**.

### Quy tắc cốt lõi:
1. **Khóa vai trò (System Prompt) 1 lần đầu phiên:** Gán vai trò cho Agent để không phải lặp lại mô tả trong các câu lệnh sau.
2. **Dùng mệnh lệnh vi mô (Micro-Prompt):** Dùng cấu trúc `[Action] + [Target] + [Constraints]` (Động từ + Đối tượng + Ràng buộc).

---

## 3. BẢNG QUY ĐỔI MẪU (VIỆT -> ANH TỐI ƯU TOKEN)

| Mục đích công việc | Câu tiếng Việt dài (Tốn ~30-50 tokens) | Prompt tiếng Anh tối ưu (Tiết kiệm ~60% tokens) |
| :--- | :--- | :--- |
| **1. Lập trình / Viết code** | *"Bạn hãy viết một đoạn code Python để đọc file Excel này và xuất ra định dạng JSON giúp tôi nhé, nhớ viết ngắn gọn thôi."* | `Write Python script: read Excel, export JSON. Keep it concise.` |
| **2. Kiểm thử / Tìm lỗi** | *"Hãy kiểm tra xem đoạn code đăng nhập này có lỗi logic hay vấn đề bảo mật nào không rồi báo lại nhé."* | `Audit login code for logic bugs & security flaws.` |
| **3. Viết tài liệu / Báo cáo** | *"Hãy tổng hợp lại các chức năng chính của dự án này thành một file markdown thật ngắn gọn và rõ ràng."* | `Summarize core project features into concise Markdown.` |
| **4. Quản lý / Chia việc** | *"Hãy chia nhỏ task phát triển tính năng mới này thành các việc nhỏ hơn và sắp xếp thứ tự ưu tiên."* | `Break down feature task into subtasks & prioritize.` |

---

## 4. KẾ HOẠCH TRIỂN KHAI THỰC TẾ
* **Giai đoạn 1:** Khai báo vai trò Agent bằng System Prompt tiếng Anh chuẩn sẵn có trong hệ thống (`agents.py`).
* **Giai đoạn 2:** Áp dụng bảng từ khóa kỹ thuật khi tương tác qua ô giao việc HUD (`🚀 Giao việc`).
* **Giai đoạn 3:** Kiểm tra hiệu suất phản hồi và độ chính xác qua Bảng hoạt động trên giao diện 3D.
