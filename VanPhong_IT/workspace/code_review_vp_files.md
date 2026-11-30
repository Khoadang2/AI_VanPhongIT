# Báo cáo Code Review: Xử lý lưu ảnh/file vào bảng VP_Files

## 1. Đánh giá chung (Code Review)
- Các đồng nghiệp (BA, DB Engineer) đã hoàn thành phân tích schema và thiết kế bảng SQL `VP_Files`.
- Tuy nhiên, backend developer (Dũng) bị lỗi `429 RESOURCE_EXHAUSTED` (vượt quota Gemini API). Do đó, backend code để xử lý logic nhận file đính kèm/ảnh copy và insert vào SQL Server `VP_Files` chưa được implement thành mã nguồn Python cụ thể trong dự án.

## 2. Vấn đề phát hiện & Rủi ro bảo mật / Hiệu năng
1. **Thiếu Unit / Integration Code:** Chưa có module Python kết nối cơ sở dữ liệu `VanPhongIT` và xử lý stream/insert dữ liệu nhị phân (`VARBINARY(MAX)`) của file/ảnh vào bảng `VP_Files`.
2. **Rủi ro Bảo mật (Security Risks):**
   - Không kiểm tra kích thước file (`Size`) và định dạng MIME (`Mime`) phía server, dẫn đến nguy cơ DoS (tải file quá lớn làm tràn bộ nhớ/DB) hoặc tấn công lưu trữ mã độc (`.exe`, `.php`, v.v.).
   - Thiếu cơ chế sanitization tên file (`Name`), dễ dính lỗi SQL Injection nếu dùng dynamic SQL hoặc Path Traversal khi lưu tạm.
3. **Hiệu năng (Performance):**
   - Lưu trữ trực tiếp `VARBINARY(MAX)` trong SQL Server thích hợp với file dung lượng nhỏ/vừa (< 2-5MB). Với file lớn, nên cân nhắc lưu file vào ổ đĩa / Blob Storage và chỉ lưu metadata + đường dẫn trong SQL.

## 3. Đề xuất & Mã nguồn minh họa (Python / pyodbc)
Đề xuất bổ sung hàm xử lý lưu file an toàn vào bảng `VP_Files`:

```python
import pyodbc

# Cấu hình kết nối SQL Server (ví dụ)
CONN_STR = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=VanPhongIT;"
    "Trusted_Connection=yes;"
)

def save_uploaded_file_to_db(name: str, mime: str, size: int, data: bytes) -> int:
    # 1. Kiểm tra giới hạn dung lượng (Ví dụ tối đa 10MB)
    MAX_SIZE = 10 * 1024 * 1024
    if size > MAX_SIZE:
        raise ValueError("File quá lớn (vượt quá 10MB)")
    
    # 2. Làm sạch tên file chống tấn công đơn giản
    safe_name = name.split("/")[-1].split("\\")[-1][:255]

    conn = pyodbc.connect(CONN_STR)
    cursor = conn.cursor()
    try:
        query = """
            INSERT INTO [dbo].[VP_Files] ([CreatedAt], [Name], [Mime], [Size], [Data])
            VALUES (GETDATE(), ?, ?, ?, ?)
        """
        cursor.execute(query, (safe_name, mime, size, data))
        conn.commit()
        
        # Lấy ID vừa insert
        cursor.execute("SELECT SCOPE_IDENTITY()")
        row = cursor.fetchone()
        return int(row[0]) if row and row[0] else 0
    finally:
        cursor.close()
        conn.close()
```

## 4. Tóm tắt kết quả
- **File đã tạo:** `workspace/code_review_vp_files.md` (báo cáo review này).
- **Lệnh đã chạy:** Đọc các file `workspace/db_design_vp_files.md`, `app.py`, `orchestrator.py`, `index.html`. Không chạy lệnh terminal thay đổi hệ thống ngoài ý muốn.
