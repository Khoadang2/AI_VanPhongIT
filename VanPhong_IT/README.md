# Văn phòng IT 3D

Chạy: `pip install -r requirements.txt`, sao chép `.env.example` thành `.env`, điền khóa, rồi `python server.py` và mở http://localhost:8000.
Xem giao diện mà không tốn token: bấm "Chạy demo" hoặc "Nạp sprint". Kiểm thử: `pytest -q`.

```
server.py              điểm vào (FastAPI)
requirements.txt  .env  .env.example  .gitignore  DESIGN.md
office/                mã Python
  paths.py             đường dẫn (nguồn duy nhất)
  agents.py            nhân viên, quyền, từ khóa, giai đoạn quy trình
  routing.py           kiểm tra việc rơi đúng người
  orchestrator.py      chia việc, chạy, nghiệm thu, tổng hợp
  workflow.py          bảng việc theo quy trình + mô phỏng
  llm.py               gọi Gemini, đo token
  ledger.py events.py  sổ việc, nhật ký
  fs_tools.py          công cụ file/lệnh của agent
  style_rules.py       quy tắc viết + bộ quét
  skills.py worktree.py
web/                   index.html, static/office_ui.js
tools/install_skills.py  cài kỹ năng vào skills/
tests/                 pytest
skills/                kỹ năng đã cài; human-writing-rules viết tay, các bộ khác do install_skills tải về
data/ logs/ uploads/ workspace/   dữ liệu lúc chạy (không đưa vào git)
```

Agent sửa mã nguồn bằng đường dẫn như `office/agents.py` hoặc `web/index.html`. Các file lõi (server.py, fs_tools, llm,
events, routing, ledger, style_rules, workflow, paths, skills) bị khóa; mở khóa bằng OFFICE_UNLOCK_CORE=1.
Thư mục `skills/` cùng tên với `office/skills.py`: giữ `office/` đứng đầu sys.path (server.py và tests đã làm sẵn).
