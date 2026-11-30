# Báo cáo phân tích yêu cầu: Lưu file/ảnh vào bảng VP_Files trong SQL Server

## 1. Mục tiêu kinh doanh
Cho phép người dùng đính kèm hoặc dán ảnh/file từ clipboard, sau đó hệ thống sẽ xử lý và lưu trữ thông tin file vào bảng `VP_Files` trong cơ sở dữ liệu SQL Server của Văn phòng IT.

---

## 2. Phân tích cấu trúc bảng `VP_Files` (SQL Server)
Dựa theo câu lệnh truy vấn mẫu:
```sql
SELECT TOP (1000) 
    [Id],       -- Khóa chính (thường là INT IDENTITY hoặc UNIQUEIDENTIFIER / GUID)
    [CreatedAt],-- Thời gian tạo / tải file lên (DATETIME / DATETIMEOFFSET)
    [Name],     -- Tên file gốc (VARCHAR / NVARCHAR)
    [Mime],     -- Định dạng MIME type của file (ví dụ: image/png, image/jpeg)
    [Size],     -- Kích thước file tính bằng byte (BIGINT / INT)
    [Data]      -- Nội dung nhị phân của file (VARBINARY(MAX))
FROM [VanPhongIT].[dbo].[VP_Files]
```

---

## 3. User Stories (Câu chuyện người dùng)

### US-01: Tải lên và dán ảnh/file vào hệ thống
- **Là một** Người dùng văn phòng,
- **Tôi muốn** có thể đính kèm file bằng nút chọn file hoặc dán trực tiếp (Ctrl+V) ảnh từ clipboard,
- **Để** hệ thống tự động nhận diện và gửi file lên backend xử lý lưu trữ.

### US-02: Lưu trữ file vào cơ sở dữ liệu SQL Server
- **Là một** Quản trị viên hệ thống / Backend Developer,
- **Tôi muốn** hệ thống nhận dữ liệu file (gồm tên, định dạng, kích thước, nội dung nhị phân) và thực hiện câu lệnh `INSERT` vào bảng `VP_Files`,
- **Để** dữ liệu file được lưu trữ an toàn, truy xuất dễ dàng khi cần thiết.

---

## 4. Tiêu chí chấp nhận (Acceptance Criteria)

- **AC-01 (Giao diện & Thao tác):**
  - Người dùng có thể bấm nút 📎 để chọn file hoặc dán ảnh trực tiếp (Ctrl+V) / kéo thả file vào giao diện.
  - Hiển thị danh sách file đính kèm với tên, kích thước, ảnh thu nhỏ (nếu là ảnh).
- **AC-02 (API Upload):**
  - Backend cung cấp endpoint nhận request tải file (ví dụ `/api/upload`), mã hóa/giải mã base64 dữ liệu file.
- **AC-03 (Lưu Database):**
  - Dữ liệu được ánh xạ đầy đủ vào các cột của `VP_Files`:
    - `CreatedAt`: Thời gian hiện tại (`GETDATE()` hoặc UTC).
    - `Name`: Tên file gốc (được định danh rõ ràng nếu dán từ clipboard như `dan_<timestamp>.png`).
    - `Mime`: Loại MIME chính xác của file.
    - `Size`: Kích thước chính xác bằng byte.
    - `Data`: Dữ liệu nhị phân (`VARBINARY(MAX)`).

---

## 5. Các giả định (Assumptions)
1. **Môi trường kết nối:** Ứng dụng Python kết nối với SQL Server thông qua thư viện `pyodbc` hoặc `pymssql` với chuỗi kết nối đã được cấu hình trong biến môi trường hoặc file config.
2. **Kích thước file:** Giới hạn kích thước file hợp lý (ví dụ dưới 10MB) để tránh vượt quá giới hạn request body hoặc gây nghẽn băng thông cột `VARBINARY(MAX)`.
3. **Đặt tên file clipboard:** Khi người dùng dán ảnh từ clipboard, hệ thống tự động sinh tên theo định dạng `dan_<timestamp>_<index>.<ext>` để tránh trùng lặp.
