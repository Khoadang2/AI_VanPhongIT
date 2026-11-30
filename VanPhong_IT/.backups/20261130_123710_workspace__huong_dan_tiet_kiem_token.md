# HƯỚNG DẪN RA LỆNH NGẮN GỌN VÀ TIẾT KIỆM TOKEN CHO AI AGENT (TIẾNG VIỆT -> TIẾNG ANH)

*Người lập: Hùng (Project Manager)*  
*Mục tiêu: Giúp người dùng dịch ý tưởng từ tiếng Việt sang tiếng Anh dạng tối giản, tiết kiệm 30-40% token, tăng tốc độ xử lý và độ chính xác của các Agent (PM, Dev, QA, Doc).*

---

## 1. PHÂN TÍCH RỦI RO & GIẢI PHÁP
* **Rủi ro:** Dịch máy tự do (Google Translate/DeepL) dài dòng, mất từ khóa kỹ thuật, gây tốn token và Agent hiểu sai ngữ cảnh.
* **Giải pháp giảm thiểu:** 
  1. Áp dụng chuẩn **System Role (Khóa vai trò)** 1 lần duy nhất đầu session.
  2. Sử dụng **Micro-Prompting (Mệnh lệnh vi mô)** dạng cấu trúc `[Action] + [Target] + [Constraint]` bằng tiếng Anh kỹ thuật (Technical English).

---

## 2. QUY TRÌNH CHUYỂN ĐỔI (VIỆT -> ANH TIẾT KIỆM TOKEN)

| Mục đích tiếng Việt | Câu dài (Tốn ~30-50 tokens) | Prompt tiếng Anh tối ưu (Tiết kiệm ~60% tokens) |
| :--- | :--- | :--- |
| **1. Yêu cầu code Python** | "Bạn hãy viết code Python đọc file Excel rồi xuất ra JSON giúp tôi, nhớ ngắn gọn thôi." | `Write Python script: read Excel, export JSON. Keep it concise.` |
| **2. Yêu cầu kiểm thử (QA)** | "Hãy kiểm tra lỗi logic và bảo mật cho đoạn code đăng nhập này xem có vấn đề gì không." | `Audit login code for logic bugs & security flaws.` |
| **3. Yêu cầu viết tài liệu (Doc)** | "Hãy tổng hợp lại các chức năng chính của dự án này thành một file markdown ngắn." | `Summarize core project features into concise Markdown.` |
| **4. Yêu cầu quản lý (PM)** | "Hãy chia nhỏ task phát triển tính năng mới thành các việc nhỏ và sắp xếp thứ tự." | `Break down feature task into subtasks & prioritize.` |

---

## 3. KẾ HOẠCH TRIỂN KHAI THEO GIAI ĐOẠN

### Giai đoạn 1: Thiết lập System Prompt chuẩn (Ngày 1)
Khóa cứng vai trò mỗi Agent bằng tiếng Anh để không phải lặp lại ngữ cảnh:
* **Dev Agent:** `You are an expert developer. Output clean, concise, production-ready code.`
* **QA Agent:** `You are a senior QA engineer. Spot bugs, security risks, and edge cases.`
* **Doc Agent:** `You are a technical writer. Write clear, structured Markdown documentation.`

### Giai đoạn 2: Ứng dụng Template Mệnh Lệnh (Hằng ngày)
Sử dụng công thức: **`[Động từ kỹ thuật] + [Đối tượng] + [Ràng buộc ngắn]`**
* Ví dụ: `Refactor this function. Optimize speed. No comments.`

### Giai đoạn 3: Đánh giá & Tối ưu (Hàng tuần)
* Theo dõi lượng token tiêu thụ trên mỗi prompt.
* Tinh chỉnh các từ khóa viết tắt hiệu quả hơn.
