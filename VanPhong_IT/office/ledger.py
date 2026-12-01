"""Sổ công việc. Có DB_SERVER trong .env thì lưu vào SQL Server (bảng dbo.VP_Tasks, tự tạo),
lỗi kết nối hoặc không cấu hình thì dùng file data/tasks.json. Luôn ghi nhật ký workspace/CONG_VIEC.md."""
import atexit
import json
import mimetypes
import os
import queue
import threading
import time
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

from agents import AGENTS, KIND
from paths import DATA_DIR, UPLOAD_DIR, WORKSPACE_DIR

load_dotenv()
FILE = DATA_DIR / "tasks.json"
NOTES = WORKSPACE_DIR / "CONG_VIEC.md"
UPLOADS = UPLOAD_DIR            # chỉ dùng khi SQL Server không dùng được
_lock = threading.RLock()       # chỉ bảo vệ file JSON và CONG_VIEC.md, KHÔNG giữ khi gọi SQL
_init_lock = threading.Lock()   # chỉ một luồng tạo bảng/MERGE một lúc
_pending = {}                   # cập nhật SQL chưa gửi được (SQL tạm lỗi): id -> {cột: giá trị}
ICON = {"pending": "⏳", "working": "🟡", "done": "✅", "error": "❌", "interrupted": "⚠️"}
UNFINISHED = ("pending", "working", "error", "interrupted")

SQL_ON = bool(os.getenv("DB_SERVER"))
DB_NAME = os.getenv("DB_NAME", "VanPhongIT")
_ready = {"ok": False}
_bad = {"until": 0.0}      # sau khi lỗi, tạm bỏ qua SQL một lúc để không bị chậm
DDL = """IF OBJECT_ID('dbo.VP_Tasks','U') IS NULL
BEGIN
 CREATE TABLE dbo.VP_Tasks (Id INT IDENTITY(1,1) PRIMARY KEY, CreatedAt DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
  UpdatedAt DATETIME2 NULL, Request NVARCHAR(400) NULL, AgentKey VARCHAR(30) NOT NULL, Person NVARCHAR(50) NULL,
  Title NVARCHAR(80) NULL, Task NVARCHAR(MAX) NOT NULL, Status VARCHAR(15) NOT NULL DEFAULT 'pending',
  Result NVARCHAR(MAX) NULL, Secs FLOAT NULL);
 CREATE INDEX IX_VP_Tasks_Status ON dbo.VP_Tasks(Status);
END"""
DDL_FILES = """IF OBJECT_ID('dbo.VP_Files','U') IS NULL
BEGIN
 CREATE TABLE dbo.VP_Files (Id INT IDENTITY(1,1) PRIMARY KEY, CreatedAt DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
  Name NVARCHAR(260) NOT NULL, Mime VARCHAR(100) NULL, Size INT NULL, Data VARBINARY(MAX) NOT NULL);
 CREATE INDEX IX_VP_Files_Name ON dbo.VP_Files(Name);
END"""


DDL_RUNS = """IF OBJECT_ID('dbo.VP_Runs','U') IS NULL
BEGIN
 CREATE TABLE dbo.VP_Runs (Id INT IDENTITY(1,1) PRIMARY KEY, StartedAt DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
  FinishedAt DATETIME2 NULL, Request NVARCHAR(MAX) NULL, Files NVARCHAR(MAX) NULL,
  Status VARCHAR(15) NOT NULL DEFAULT 'running', Final NVARCHAR(MAX) NULL);
END"""
DDL_EVENTS = """IF OBJECT_ID('dbo.VP_Events','U') IS NULL
BEGIN
 CREATE TABLE dbo.VP_Events (Id BIGINT IDENTITY(1,1) PRIMARY KEY, RunId INT NULL, At DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
  Type VARCHAR(30) NOT NULL, AgentKey VARCHAR(30) NULL, TaskIndex INT NULL, Msg NVARCHAR(MAX) NULL);
 CREATE INDEX IX_VP_Events_Run ON dbo.VP_Events(RunId);
END"""
DDL_FILEOPS = """IF OBJECT_ID('dbo.VP_FileOps','U') IS NULL
BEGIN
 CREATE TABLE dbo.VP_FileOps (Id BIGINT IDENTITY(1,1) PRIMARY KEY, RunId INT NULL, At DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
  AgentKey VARCHAR(30) NULL, Tool VARCHAR(30) NOT NULL, Path NVARCHAR(400) NULL, Ok BIT NOT NULL,
  OldText NVARCHAR(MAX) NULL, NewText NVARCHAR(MAX) NULL);
 CREATE INDEX IX_VP_FileOps_Run ON dbo.VP_FileOps(RunId);
END"""
DDL_AGENTS = """IF OBJECT_ID('dbo.VP_Agents','U') IS NULL
 CREATE TABLE dbo.VP_Agents (AgentKey VARCHAR(30) PRIMARY KEY, Person NVARCHAR(50) NULL, Name NVARCHAR(80) NULL,
  Role NVARCHAR(300) NULL, Kind VARCHAR(10) NULL)"""
DDL_TASK_RUN = "IF COL_LENGTH('dbo.VP_Tasks','RunId') IS NULL ALTER TABLE dbo.VP_Tasks ADD RunId INT NULL"
FILE_TOOLS = ("write_file", "edit_file", "write_report", "delete_path", "make_dir")


def _now():
    return datetime.now().strftime("%d/%m %H:%M")


# ------------------------------------------------------------ SQL Server
def _driver(pyodbc):
    ds = [d for d in pyodbc.drivers() if d.startswith("ODBC Driver") and "SQL Server" in d]
    if not ds:
        raise RuntimeError("Máy chưa có 'ODBC Driver for SQL Server' (tải msodbcsql18 của Microsoft)")
    return os.getenv("DB_DRIVER") or sorted(ds)[-1]


def _brace(v) -> str:
    """Giá trị có dấu ; hoặc } vẫn hợp lệ trong chuỗi kết nối ODBC khi bọc trong {}."""
    return "{" + str(v or "").replace("}", "}}") + "}"


def _run(sql, params=(), fetch=None, db=None):
    import pyodbc  # pip install pyodbc  (cần ODBC Driver 18 for SQL Server)
    cs = (f"DRIVER={{{_driver(pyodbc)}}};SERVER={os.getenv('DB_SERVER')};"
          f"DATABASE={db or DB_NAME};UID={_brace(os.getenv('DB_USER'))};PWD={_brace(os.getenv('DB_PASSWORD'))};"
          "Encrypt=yes;TrustServerCertificate=yes;")
    c = pyodbc.connect(cs, timeout=10, autocommit=True)
    try:
        cur = c.execute(sql, params)
        return cur.fetchall() if fetch == "all" else cur.fetchone() if fetch == "one" else None
    finally:
        c.close()


def _ensure():
    if _ready["ok"]:
        return
    with _init_lock:
        if not _ready["ok"]:
            _ensure_locked()


def _ensure_locked():
    _run(f"IF DB_ID(N'{DB_NAME}') IS NULL CREATE DATABASE [{DB_NAME}]", db="master")
    _run(DDL)
    _run(DDL_FILES)
    for d in (DDL_RUNS, DDL_EVENTS, DDL_FILEOPS, DDL_AGENTS, DDL_TASK_RUN):
        _run(d)
    for k, a in AGENTS.items():
        _run("MERGE dbo.VP_Agents AS t USING (SELECT ? AS K) s ON t.AgentKey=s.K "
             "WHEN MATCHED THEN UPDATE SET Person=?,Name=?,Role=?,Kind=? "
             "WHEN NOT MATCHED THEN INSERT(AgentKey,Person,Name,Role,Kind) VALUES(?,?,?,?,?);",
             (k, a.get("person"), a["name"], a["role"], KIND.get(k), k, a.get("person"), a["name"], a["role"], KIND.get(k)))
    _ready["ok"] = True


def _s_load():
    rows = _run("SELECT Id,CreatedAt,Request,AgentKey,Person,Title,Task,Status,Result,Secs "
                "FROM dbo.VP_Tasks ORDER BY Id", fetch="all")
    return [{"id": r[0], "time": r[1].strftime("%d/%m %H:%M"), "request": r[2] or "", "agent": r[3],
             "person": r[4], "title": r[5], "task": r[6], "status": r[7], "result": r[8] or "",
             "secs": r[9]} for r in rows]


def _s_add(request, agent, task, person, title, run_id=None):
    r = _run("INSERT INTO dbo.VP_Tasks(Request,AgentKey,Person,Title,Task,RunId) OUTPUT INSERTED.Id VALUES(?,?,?,?,?,?)",
             (request[:400], agent, person, title, task, run_id), "one")
    return int(r[0])


def _s_update(tid, kw):
    cols = {"status": "Status", "result": "Result", "secs": "Secs"}
    sets = [(cols[k], v) for k, v in kw.items() if k in cols]
    if sets:
        _run("UPDATE dbo.VP_Tasks SET " + ",".join(f"{c}=?" for c, _ in sets) + ",UpdatedAt=SYSDATETIME() WHERE Id=?",
             tuple(v for _, v in sets) + (tid,))


def _s_save_file(name, data, mime):
    r = _run("INSERT INTO dbo.VP_Files(Name,Mime,Size,Data) OUTPUT INSERTED.Id VALUES(?,?,?,?)",
             (name, mime, len(data), data), "one")
    return int(r[0])


def _s_get_file(name):
    r = _run("SELECT TOP 1 Data,Mime FROM dbo.VP_Files WHERE Name=? ORDER BY Id DESC", (name,), "one")
    return (bytes(r[0]), r[1] or "") if r else None


# ------------------------------------------------------------ file JSON
def _j_load():
    if not FILE.exists():
        return []
    try:
        ts = json.loads(FILE.read_text(encoding="utf-8"))
    except Exception as e:
        bad = FILE.with_name(f"tasks.corrupt.{datetime.now():%Y%m%d_%H%M%S}.json")
        try:
            FILE.replace(bad)
            print(f"tasks.json hỏng ({e}), đã đổi tên thành {bad.name}", flush=True)
        except OSError:
            pass
        return []
    if SQL_ON and any(t["id"] > 0 for t in ts):
        # SQL bật: id dương thuộc về SQL, nên việc cũ trong JSON chuyển sang id âm để không nhầm
        for t in ts:
            if t["id"] > 0:
                t["id"] = -t["id"]
        _j_save(ts)
    return ts


def _j_save(ts):
    tmp = FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(ts, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, FILE)           # ghi nguyên tử: mất điện giữa chừng vẫn còn bản cũ nguyên vẹn


def _j_add(request, agent, task, person, title, run_id=None):
    ts = _j_load()
    n = max([abs(t["id"]) for t in ts], default=0) + 1
    tid = -n if SQL_ON else n        # SQL bật: id âm = việc lưu trong JSON, tách khỏi id của SQL
    ts.append({"id": tid, "time": _now(), "request": request[:200], "agent": agent, "person": person,
               "title": title, "task": task, "status": "pending", "result": "", "run": run_id})
    _j_save(ts)
    return tid


def _j_update(tid, kw):
    ts = _j_load()
    for t in ts:
        if t["id"] == tid:
            t.update(kw)
    _j_save(ts)


def _try_sql(fn, *a):
    """Trả (True, kết quả) nếu SQL chạy được, ngược lại (False, None) để dùng file JSON.
    Lỗi thì tạm tắt SQL 60 giây (thiếu pyodbc thì tắt luôn), tránh mỗi thao tác lại chờ timeout."""
    if SQL_ON and time.time() >= _bad["until"]:
        try:
            _ensure()
            return True, fn(*a)
        except Exception as e:
            _bad["until"] = float("inf") if isinstance(e, ImportError) else time.time() + 60
            print(f"SQL Server lỗi, dùng file JSON ({'đến khi chạy lại server' if isinstance(e, ImportError) else 'thử lại sau 60s'}): {e}", flush=True)
    return False, None


# ------------------------------------------------------------ API công khai
def _flush_pending():
    for tid in list(_pending):
        kw = _pending[tid]
        ok, _ = _try_sql(_s_update, tid, kw)
        if not ok:
            return
        _pending.pop(tid, None)


def load() -> list:
    ok, rows = _try_sql(_s_load)
    with _lock:
        local = _j_load()
    if not ok:
        return local
    return rows + [t for t in local if t["id"] < 0]      # việc ghi lúc SQL lỗi vẫn hiện


def add(request: str, agent: str, task: str, run_id=None) -> int:
    a = AGENTS.get(agent, {})
    args = (request, agent, task, a.get("person", agent), a.get("name", agent), run_id)
    ok, tid = _try_sql(_s_add, *args)
    if not ok:
        with _lock:
            tid = _j_add(*args)
    _notes()
    return tid


def update(tid: int, **kw):
    if SQL_ON and tid > 0:
        _flush_pending()
        ok, _ = _try_sql(_s_update, tid, kw)
        if not ok:
            _pending.setdefault(tid, {}).update(kw)       # gửi lại khi SQL sống lại, không mất cập nhật
    else:
        with _lock:
            _j_update(tid, kw)
    _notes()


# ------------------------------------------------------------ lượt chạy, sự kiện, thao tác file
def _s_run_start(request, files):
    r = _run("INSERT INTO dbo.VP_Runs(Request,Files) OUTPUT INSERTED.Id VALUES(?,?)",
             (request, ", ".join(files or []) or None), "one")
    return int(r[0])


def _s_run_finish(run_id, status, final):
    _run("UPDATE dbo.VP_Runs SET FinishedAt=SYSDATETIME(),Status=?,Final=? WHERE Id=?", (status, final, run_id))


def _s_event(run_id, ev):
    _run("INSERT INTO dbo.VP_Events(RunId,Type,AgentKey,TaskIndex,Msg) VALUES(?,?,?,?,?)",
         (run_id, str(ev.get("type"))[:30], ev.get("agent"), ev.get("index"), str(ev.get("msg") or "")))
    if ev.get("type") == "tool" and ev.get("name") in FILE_TOOLS:
        _run("INSERT INTO dbo.VP_FileOps(RunId,AgentKey,Tool,Path,Ok,OldText,NewText) VALUES(?,?,?,?,?,?,?)",
             (run_id, ev.get("agent"), ev["name"], str(ev.get("target") or "")[:400], 1 if ev.get("ok") else 0,
              ev.get("old"), ev.get("detail")))


_evq = queue.Queue(maxsize=2000)     # đầy thì bỏ sự kiện, không để RAM phình khi SQL chậm


def _ev_loop():
    while True:
        run_id, ev = _evq.get()
        _try_sql(_s_event, run_id, ev)      # lỗi SQL chỉ bỏ qua, không làm chậm hay hỏng lượt chạy


threading.Thread(target=_ev_loop, daemon=True).start()


def run_start(request: str, files=None):
    ok, rid = _try_sql(_s_run_start, request, files)
    return rid if ok else None


def run_finish(run_id, status: str, final: str):
    if run_id:
        _try_sql(_s_run_finish, run_id, status, (final or "")[:100000])


def log_event(run_id, ev: dict):
    """Ghi mọi sự kiện (hàng đợi nền) vào dbo.VP_Events; thao tác file ghi thêm vào dbo.VP_FileOps."""
    if SQL_ON and run_id:
        try:
            _evq.put_nowait((run_id, ev))
        except queue.Full:
            pass


# ------------------------------------------------------------ file khách đính kèm
def save_file(name: str, data: bytes) -> dict:
    """Lưu file khách đính kèm vào SQL Server (bảng dbo.VP_Files).
    Chỉ khi SQL lỗi hoặc chưa cấu hình mới ghi tạm vào thư mục uploads/."""
    name = Path(name).name or "file"
    mime = mimetypes.guess_type(name)[0] or "application/octet-stream"
    ok, fid = _try_sql(_s_save_file, name, data, mime)
    if ok:
        return {"name": name, "size": len(data), "store": "sql", "id": fid}
    UPLOADS.mkdir(exist_ok=True)
    (UPLOADS / name).write_bytes(data)
    print(f"[FILE] SQL không dùng được, đã lưu {name} vào thư mục uploads/", flush=True)
    return {"name": name, "size": len(data), "store": "disk"}


def get_file(name: str):
    """Trả (bytes, mime) của file khách đính kèm, hoặc None. Tìm trong SQL trước, rồi tới uploads/."""
    name = Path(name).name
    ok, r = _try_sql(_s_get_file, name)
    if ok and r:
        return r
    p = UPLOADS / name
    if p.is_file():
        return p.read_bytes(), mimetypes.guess_type(name)[0] or ""
    return None


def unfinished() -> list:
    return [t for t in load() if t["status"] in UNFINISHED]


def mark_interrupted():
    """Gọi khi server khởi động: việc đang dở lần trước thành 'interrupted'."""
    for t in load():
        if t["status"] in ("pending", "working"):
            update(t["id"], status="interrupted")


_dirty = {"v": False}
_timer = {"t": None}


def _notes():
    """Đánh dấu cần ghi CONG_VIEC.md. Gộp nhiều cập nhật liên tiếp, tối đa 1 lần ghi mỗi 2 giây
    (trước đây mỗi lần cập nhật đều tải lại cả bảng rồi ghi lại cả file)."""
    with _lock:
        _dirty["v"] = True
        t = _timer["t"]
        if t is None or not t.is_alive():
            t = threading.Timer(2.0, _notes_now)
            t.daemon = True
            _timer["t"] = t
            t.start()


def _notes_now():
    while True:
        with _lock:
            if not _dirty["v"]:
                return
            _dirty["v"] = False
        try:
            _write_notes(load())
        except Exception as e:
            print("Không ghi được CONG_VIEC.md:", e, flush=True)
            return


atexit.register(_notes_now)     # tắt server thì ghi nốt


def _write_notes(ts: list):
    un = [t for t in ts if t["status"] not in ("done", "superseded")]
    L = ["# Nhật ký công việc văn phòng IT", f"_Cập nhật: {_now()}_", "",
         f"## Chưa hoàn thành ({len(un)})"]
    L += [f"- {ICON.get(t['status'], '•')} **#{t['id']} {t['person']}** ({t['title']}): {t['task']}"
          for t in un] or ["- Không còn việc dở 🎉"]
    L += ["", "## Theo từng người"]
    by = {}
    for t in ts:
        by.setdefault((t["person"], t["title"]), []).append(t)
    for (p, title), items in sorted(by.items()):
        L.append(f"### {p} ({title})")
        for t in items:
            L.append(f"- {ICON.get(t['status'], '•')} #{t['id']} [{t['time']}] {t['task']}")
            if t["status"] == "done" and t.get("result"):
                L.append(f"  - Kết quả: {' '.join(t['result'].split())[:200]}")
    NOTES.write_text("\n".join(L) + "\n", encoding="utf-8")