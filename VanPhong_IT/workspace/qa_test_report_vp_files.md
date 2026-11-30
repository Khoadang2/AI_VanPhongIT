# Báo cáo Kiểm thử (QA Test Report) - Chức năng Upload và Lưu trữ File vào `VP_Files`

## 1. Mục tiêu Kiểm thử
Xác thực độ tin cậy, tính toàn vẹn dữ liệu, khả năng xử lý ngoại lệ và hiệu năng của chức năng upload file/ảnh (bao gồm cả thao tác dán ảnh từ clipboard) và lưu trữ vào bảng `VP_Files` trong cơ sở dữ liệu SQL Server.

---

## 2. Kịch bản Kiểm thử (Test Cases)

### A. Test Cases Bình thường (Normal / Positive Test Cases)

| ID | Tiêu đề Test Case | Các bước thực hiện | Dữ liệu kiểm thử | Kết quả mong đợi |
|:---|:---|:---|:---|:---|
| **TC_NORM_01** | Upload file ảnh hợp lệ qua nút chọn file | 1. Mở giao diện.<br>2. Click nút chọn file.<br>3. Chọn file ảnh (PNG/JPG, kích thước < 2MB).<br>4. Nhấn nút Gửi/Lưu. | File `test_avatar.png` (500 KB, image/png) | - File được tải lên thành công.<br>- Dữ liệu được ghi vào bảng `VP_Files` với `Name`, `Mime`, `Size`, `Data` chính xác.<br>- Giao diện hiển thị thông báo thành công và preview ảnh. |
| **TC_NORM_02** | Dán ảnh trực tiếp từ Clipboard (Ctrl + V) | 1. Copy một ảnh vào clipboard (Chụp màn hình hoặc copy ảnh từ web).<br>2. Focus vào vùng nhập liệu/chat.<br>3. Nhấn `Ctrl + V`.<br>4. Kiểm tra preview và nhấn Gửi. | Ảnh clipboard (`image/png`) | - Hệ thống nhận diện sự kiện `paste`, trích xuất file ảnh.<br>- Tạo tên tự động (ví dụ: `clipboard_YYYYMMDD_HHMMSS.png`).<br>- Lưu thành công vào `VP_Files` trong SQL Server. |
| **TC_NORM_03** | Upload file tài liệu văn bản hợp lệ | 1. Chọn file PDF hoặc DOCX.<br>2. Gửi file lên hệ thống. | File `baocao.pdf` (1.2 MB, application/pdf) | - Lưu trữ thành công vào `VP_Files` với định dạng MIME `application/pdf`. |

---

### B. Test Cases Biên (Boundary Test Cases)

| ID | Tiêu đề Test Case | Các bước thực hiện | Dữ liệu kiểm thử | Kết quả mong đợi |
|:---|:---|:---|:---|:---|
| **TC_BND_01** | Upload file có kích thước rỗng (0 bytes) | 1. Tạo file text trống `empty.txt` (0 bytes).<br>2. Upload lên hệ thống. | File `empty.txt` (0 KB) | - Hệ thống từ chối hoặc cảnh báo "File không có nội dung (0 bytes)" trước khi lưu vào DB. |
| **TC_BND_02** | Upload file đạt giới hạn cho phép tối đa (ví dụ: 10 MB) | 1. Chuẩn bị file đúng 10 MB.<br>2. Upload lên hệ thống. | File `large_10mb.bin` (10,485,760 bytes) | - Xử lý thành công, không gây timeout hoặc tràn bộ nhớ cột `VARBINARY(MAX)`. |
| **TC_BND_03** | Upload file vượt ngưỡng giới hạn (ví dụ: 10.1 MB) | 1. Chuẩn bị file 10.1 MB.<br>2. Upload lên hệ thống. | File `oversize.mp4` (10,500,000 bytes) | - Hệ thống chặn ngay tại client hoặc backend, trả về lỗi: "Kích thước file vượt quá giới hạn cho phép (10MB)". |
| **TC_BND_04** | Tên file cực dài (255+ ký tự) | 1. Đặt tên file dài 300 ký tự.<br>2. Upload lên. | File `a...a.png` (300 ký tự) | - Backend hoặc DB cắt ngắn (truncate) hoặc xử lý an toàn, không gây lỗi cú pháp SQL (SQL Exception). |

---

### C. Test Cases Lỗi (Error / Negative Test Cases)

| ID | Tiêu đề Test Case | Các bước thực hiện | Dữ liệu kiểm thử | Kết quả mong đợi |
|:---|:---|:---|:---|:---|
| **TC_ERR_01** | Định dạng file không được hỗ trợ / độc hại | 1. Đổi tên file script `.exe` hoặc `.bat` thành `.png` hoặc upload trực tiếp.<br>2. Gửi lên hệ thống. | File `malware.exe` hoặc file script độc hại | - Hệ thống kiểm tra phần mở rộng / MIME type thực tế, từ chối lưu trữ và thông báo lỗi định dạng không hợp lệ. |
| **TC_ERR_02** | Mất kết nối Cơ sở dữ liệu (SQL Server Disconnected) | 1. Ngắt kết nối SQL Server (hoặc cấu hình sai chuỗi kết nối tạm thời).<br>2. Thực hiện upload file. | File ảnh hợp lệ `photo.jpg` | - Hệ thống catch ngoại lệ `pyodbc.Error`, không bị crash (Internal Server Error 500 cụt lủn), trả về thông báo lỗi thân thiện: "Không thể kết nối cơ sở dữ liệu, vui lòng thử lại sau". |
| **TC_ERR_03** | Request thiếu dữ liệu nhị phân (Data) | 1. Gửi HTTP POST request thiếu trường `Data` hoặc trường `Size`. | Payload thiếu trường dữ liệu | - Trả về mã lỗi HTTP 400 Bad Request kèm mô tả thiếu tham số bắt buộc. |

---

## 3. Các Lỗi Tiềm Ẩn Đã Nhận Diện (Potential Risks & Bugs)

1. **Rủi ro tràn bộ nhớ (Memory Exhaustion) khi xử lý file lớn:**
   - Nếu backend đọc toàn bộ file `VARBINARY(MAX)` vào bộ nhớ RAM cùng lúc cho nhiều request đồng thời, server Python có thể gặp sự cố `MemoryError`.
   - *Khuyến nghị:* Sử dụng phương pháp đọc ghi theo từng chunk (chunking) khi stream dữ liệu nhị phân lớn từ/đến SQL Server.

2. **Lỗi bảo mật XSS / RCE qua tên file (File Name Injection):**
   - Nếu tên file chứa các ký tự đặc biệt hoặc mã độc HTML/JS (`<script>...`), khi hiển thị trực tiếp trên giao diện quản trị mà không sanitize/escape, có thể dẫn đến lỗ hổng XSS.
   - *Khuyến nghị:* Chuẩn hóa tên file (`secure_filename`) và sanitize toàn bộ chuỗi `Name` trước khi render ra HTML.

3. **Xung đột tên file khi dán clipboard hàng loạt:**
   - Nếu người dùng dán nhiều ảnh liên tiếp trong cùng một giây, tên sinh tự động có thể bị trùng lặp.
   - *Khuyến nghị:* Kết hợp `timestamp` microsecond và `UUID` ngắn vào tên file sinh từ clipboard.

4. **Quá tải dung lượng Database (Database Bloat):**
   - Lưu trữ trực tiếp file nhị phân (`VARBINARY(MAX)`) trong SQL Server có thể làm dung lượng file `.mdf` tăng trưởng phi mã, ảnh hưởng đến hiệu năng backup/restore và tốc độ truy vấn.
   - *Khuyến nghị:* Cân nhắc giải pháp lưu file vào thư mục lưu trữ (File System / Cloud Storage) và chỉ lưu đường dẫn (URL/Path) vào SQL Server nếu lượng file tải lên quá lớn.
