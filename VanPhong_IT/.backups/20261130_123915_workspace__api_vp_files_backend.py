import base64
import pyodbc
from fastapi import APT, FastAPI, HTTPException
from pydantic import BaseModel

DB_CONN_STR = "DRIVER={ODBC Driver 17 for SQL Server};SERVER=.;DATABASE=VanPhongIT;Trusted_Connection=yes;"

class FileUploadRequest(BaseModel):
    name: str
    data: str  # Base64 string

def save_base64_to_vp_files(name: str, base64_data: str) -> int:
    try:
        raw = base64.b64decode(base64_data)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid base64 encoding: {e}")
    
    size = len(raw)
    ext = name[name.rfind('.'):].lower() if '.' in name else ''
    mime_map = {
        '.png': 'image/png',
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.gif': 'image/gif',
        '.pdf': 'application/pdf',
        '.txt': 'text/plain'
    }
    mime = mime_map.get(ext, 'application/octet-stream')

    try:
        conn = pyodbc.connect(DB_CONN_STR, timeout=10)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO VP_Files (CreatedAt, Name, Mime, Size, Data) VALUES (GETDATE(), ?, ?, ?, ?)",
            name, mime, size, raw
        )
        conn.commit()
        
        cursor.execute("SELECT IDENT_CURRENT('VP_Files')")
        row = cursor.fetchone()
        file_id = int(row[0]) if row else 0
        
        cursor.close()
        conn.close()
        return file_id
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e}")
