import os
import re
import shutil
import subprocess
import sys
import webbrowser
from datetime import datetime
from functools import wraps
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).parent            # cả thư mục VanPhong_IT
BACKUP = ROOT / ".backups"
TRASH = ROOT / ".trash"
for d in (BACKUP, TRASH, ROOT / "workspace", ROOT / "uploads"):
    d.mkdir(exist_ok=True)

# Không agent nào được đọc hoặc ghi
PROTECTED = {".env", ".venv", "logs", "__pycache__", ".git", ".backups", ".trash"}

# File lõi: đọc được nhưng không được sửa.
# Muốn agent sửa luôn cả file lõi: thêm OFFICE_UNLOCK_CORE=1 vào .env (rồi khởi động lại server)
LOCKED = set() if os.getenv("OFFICE_UNLOCK_CORE") == "1" else {
    "server.py", "fs_tools.py", "llm.py", "events.py"}

# Cho phép agent chạy lệnh / mở ứng dụng trên máy thật. Tắt bằng OFFICE_SHELL=0 trong .env
SHELL_ON = os.getenv("OFFICE_SHELL", "1") != "0"

# Lệnh bị chặn (danh sách chặn chỉ là lớp bảo vệ cơ bản, KHÔNG phải sandbox)
BLOCKED_CMD = re.compile(
    r"(\bformat\s+[a-z]:|\bdiskpart\b|\bshutdown\b|\brestart-computer\b|\bstop-computer\b|"
    r"\brm\s+-rf\s+(/|~|[a-z]:)|\brd\s+/s\b|\brmdir\s+/s\b|\bdel\s+/[sfq]|"
    r"\bremove-item\b.*-recurse|\breg\s+(delete|add)\b|\bbcdedit\b|\bnet\s+user\b|"
    r"\bcipher\s+/w|\bmkfs\b|\bdd\s+if=|\.env\b|\.venv\b)", re.I)

EMIT = lambda *a, **k: None
CURRENT = {"agent": None}


def _safe(rel: str, write: bool = False) -> Path:
    p = (ROOT / rel).resolve()
    root = ROOT.resolve()
    if p != root and root not in p.parents:
        raise ValueError("Đường dẫn nằm ngoài thư mục dự án")
    parts = p.relative_to(root).parts
    if any(part in PROTECTED for part in parts):
        raise ValueError("Đường dẫn được bảo vệ")
    if write and "/".join(parts) in LOCKED:
        raise ValueError(f"{rel} là file lõi, không được sửa")
    return p


def _backup(p: Path):
    if p.is_file():
        rel = p.relative_to(ROOT.resolve()).as_posix().replace("/", "__")
        shutil.copy2(p, BACKUP / f"{datetime.now():%Y%m%d_%H%M%S}_{rel}")


def _tool(fn):
    @wraps(fn)
    def inner(*args, **kwargs):
        label = f"{fn.__name__}({', '.join(str(a)[:40] for a in args)})"
        try:
            result = fn(*args, **kwargs)
            EMIT("tool", agent=CURRENT["agent"], msg=label)
            return result
        except Exception as e:
            EMIT("tool", agent=CURRENT["agent"], msg=f"{label} lỗi: {e}")
            return f"LỖI: {e}"
    return inner


# ---------------------------------------------------------------- File
@_tool
def list_dir(path: str = ".") -> str:
    """Liệt kê file và thư mục. path tương đối so với thư mục dự án, ví dụ '.', 'workspace', 'uploads'."""
    p = _safe(path)
    if not p.is_dir():
        return "Không phải thư mục."
    items = [i for i in p.iterdir() if i.name not in PROTECTED]
    items.sort(key=lambda x: (x.is_file(), x.name))
    return "\n".join(("[DIR] " if i.is_dir() else "      ") + i.name for i in items) or "(trống)"


@_tool
def read_file(path: str) -> str:
    """Đọc một file văn bản/code trong dự án (tối đa 60000 ký tự)."""
    p = _safe(path)
    if not p.is_file():
        return "Không tìm thấy file."
    try:
        return p.read_text(encoding="utf-8")[:60000]
    except UnicodeDecodeError:
        return "File nhị phân (ảnh/pdf...), không đọc được dạng chữ."


@_tool
def make_dir(path: str) -> str:
    """Tạo thư mục (kể cả thư mục cha)."""
    _safe(path, write=True).mkdir(parents=True, exist_ok=True)
    return f"Đã tạo thư mục {path}"


@_tool
def write_file(path: str, content: str) -> str:
    """Tạo mới hoặc ghi đè một file. File cũ được tự sao lưu. Tự tạo thư mục cha."""
    p = _safe(path, write=True)
    _backup(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return f"Đã ghi {path} ({len(content)} ký tự)"


@_tool
def write_report(path: str, content: str) -> str:
    """Ghi báo cáo/ghi chú dạng văn bản (ví dụ 'workspace/bao_cao.md'). Chỉ được ghi trong thư mục workspace/."""
    p = _safe(path, write=True)
    if p.relative_to(ROOT.resolve()).parts[:1] != ("workspace",):
        return "Chỉ được ghi báo cáo trong thư mục workspace/."
    _backup(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return f"Đã ghi báo cáo {path} ({len(content)} ký tự)"


@_tool
def edit_file(path: str, old_text: str, new_text: str) -> str:
    """Sửa file: thay đúng một đoạn old_text bằng new_text. old_text phải xuất hiện đúng 1 lần. Ưu tiên cách này khi sửa file có sẵn."""
    p = _safe(path, write=True)
    if not p.is_file():
        return "Không tìm thấy file."
    text = p.read_text(encoding="utf-8")
    n = text.count(old_text)
    if n != 1:
        return f"old_text xuất hiện {n} lần, cần đúng 1 lần. Hãy đọc lại file và chọn đoạn dài hơn."
    _backup(p)
    p.write_text(text.replace(old_text, new_text), encoding="utf-8")
    return f"Đã sửa {path}"


@_tool
def delete_path(path: str) -> str:
    """Xóa file hoặc thư mục (chuyển vào thùng rác .trash, có thể khôi phục)."""
    p = _safe(path, write=True)
    if not p.exists():
        return "Không tồn tại."
    shutil.move(str(p), str(TRASH / f"{datetime.now():%Y%m%d_%H%M%S}_{p.name}"))
    return f"Đã chuyển {path} vào thùng rác"


@_tool
def run_python(path: str) -> str:
    """Chạy một file Python (tối đa 30 giây) và trả về kết quả hoặc lỗi."""
    p = _safe(path)
    if p.suffix != ".py" or not p.is_file():
        return "Chỉ chạy được file .py có tồn tại."
    r = subprocess.run([sys.executable, str(p)], cwd=p.parent, capture_output=True,
                       text=True, timeout=30)
    return f"exit={r.returncode}\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}"


# ------------------------------------------------------- Điều khiển máy
@_tool
def run_command(command: str, folder: str = ".", background: bool = False, timeout: int = 60) -> str:
    """Chạy một lệnh terminal (cmd trên Windows) trên máy thật, ví dụ 'go build ./cmd', 'npm install', 'git status', 'dir'.
    folder: thư mục chạy lệnh, tương đối so với thư mục dự án (mặc định '.').
    background=True: chạy nền trong cửa sổ mới, dùng cho server/tiến trình chạy lâu (go run, npm run dev...).
    timeout: số giây tối đa khi chạy thường (1-300). Trả về mã thoát và kết quả."""
    if not SHELL_ON:
        return "Chức năng điều khiển máy đang tắt (OFFICE_SHELL=0)."
    if BLOCKED_CMD.search(command):
        return "LỆNH BỊ CHẶN vì có thể nguy hiểm. Hãy dùng cách khác."
    cwd = _safe(folder)
    if not cwd.is_dir():
        return "Thư mục không tồn tại."
    if background:
        flags = subprocess.CREATE_NEW_CONSOLE if os.name == "nt" else 0
        proc = subprocess.Popen(command, shell=True, cwd=cwd, creationflags=flags)
        return f"Đã chạy nền (PID {proc.pid}) trong cửa sổ mới."
    timeout = max(1, min(int(timeout), 300))
    full = f"chcp 65001 >nul & {command}" if os.name == "nt" else command
    try:
        r = subprocess.run(full, shell=True, cwd=cwd, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired:
        return f"Quá {timeout}s nên đã dừng. Nếu là server/tiến trình chạy lâu, hãy dùng background=true."
    return f"exit={r.returncode}\n{r.stdout[-4000:]}\n{r.stderr[-3000:]}"


@_tool
def open_path(target: str) -> str:
    """Mở một file/thư mục trong dự án, hoặc một địa chỉ web (http/https), bằng ứng dụng mặc định của máy."""
    if not SHELL_ON:
        return "Chức năng điều khiển máy đang tắt (OFFICE_SHELL=0)."
    if re.match(r"https?://", target, re.I):
        webbrowser.open(target)
        return f"Đã mở {target} trên trình duyệt."
    p = _safe(target)
    if not p.exists():
        return "Không tồn tại."
    if os.name == "nt":
        os.startfile(str(p))
    else:
        subprocess.Popen(["xdg-open", str(p)])
    return f"Đã mở {target}"


READ = [list_dir, read_file]
REPORT = READ + [write_report]          # chỉ đọc code + ghi báo cáo vào workspace/
WRITE = READ + [make_dir, write_file, edit_file, delete_path]
COMPUTER = [run_command, open_path]

PERMS = {
    "frontend": WRITE + COMPUTER, "backend": WRITE + COMPUTER,
    "database": WRITE + COMPUTER, "devops": WRITE + COMPUTER,
    "writer": WRITE,
    "tester": WRITE + [run_python] + COMPUTER,
    "reviewer": REPORT, "security": REPORT, "architect": REPORT,
    "ba": REPORT, "pm": REPORT, "ux": REPORT,
    "giam_doc": [],
}


def tools_for(agent_key: str):
    return PERMS.get(agent_key, [])