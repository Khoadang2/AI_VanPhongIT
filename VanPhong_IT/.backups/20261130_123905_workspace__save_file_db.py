import base64
import pyodbc
from pathlib import Path

DB_CONN_STR = "DRIVER={ODBC Driver 17 for SQL Server};SERVER=.;DATABASE=VanPhongIT;Trusted_Connection=yes;"

def save_uploaded_file_to_db(filepath: str):
    p = Path(filepath)
    if not p.exists():
        print(f"File không tồn tại: {filepath}")
        return
    
    raw = p.read_bytes()
    name = p.name
    size = len(raw)
    
    ext = p.suffix.lower()
    mime_map = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".gif": "image/gif",
        ".pdf": "application/pdf",
        ".txt": "text/plain",
    }
    mime = mime_map.get(ext, "application/octet-stream")
    
    try:
        conn = pyodbc.connect(DB_CONN_STR, timeout=5)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO VP_Files (CreatedAt, Name, Mime, Size, Data) VALUES (GETDATE(), ?, ?, ?, ?)",
            name, mime, size, raw
        )
        conn.commit()
        cursor.close()
        conn.close()
        print(f"Đã lưu thành công file '{name}' vào bảng VP_Files!")
    except Exception as e:
        print(f"Lỗi khi lưu vào SQL Server: {e}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        save_uploaded_file_to_db(sys.argv[1])
    else:
        print("Sử dụng: python save_file_db.py <đường_dẫn_file>")
