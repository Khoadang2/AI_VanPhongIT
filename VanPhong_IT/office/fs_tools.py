import inspect
import json
import os
import re
import shutil
import subprocess
import sys
import webbrowser
from datetime import datetime
from functools import wraps
from pathlib import Path
from paths import ROOT_DIR

from dotenv import load_dotenv

from agents import AGENTS, KIND

load_dotenv()

ROOT = ROOT_DIR      # cả thư mục VanPhong_IT
BACKUP = ROOT / ".backups"
TRASH = ROOT / ".trash"
for d in (BACKUP, TRASH, ROOT / "workspace", ROOT / "uploads"):
    d.mkdir(exist_ok=True)

# Không agent nào được đọc hoặc ghi (so khớp không phân biệt hoa thường; mọi tên bắt đầu bằng .env cũng bị chặn)
PROTECTED = {".venv", "logs", "__pycache__", ".git", ".backups", ".trash"}
TOP_PROTECTED = {"data"}      # chỉ chặn ở thư mục gốc (data/tasks.json của sổ công việc)
PROTECTED_PREFIX = (".env",)

# File lõi: đọc được nhưng không được sửa. Mở khóa: OFFICE_UNLOCK_CORE=1 trong .env (rồi khởi động lại server)
CORE = {"server.py", "office/fs_tools.py", "office/llm.py", "office/events.py", "office/routing.py", "office/ledger.py", "office/style_rules.py", "office/workflow.py", "office/paths.py", "office/skills.py"}
LOCKED = set() if os.getenv("OFFICE_UNLOCK_CORE") == "1" else set(CORE)
LOCKED_LOWER = {x.lower() for x in LOCKED}

# Tên file được phép rỗng (write_file từ chối nội dung rỗng cho mọi file khác)
EMPTY_OK = {"__init__.py", ".gitkeep", ".gitignore"}

# File không bao giờ được xóa, kể cả khi đã mở khóa (xóa xong là hệ thống hỏng)
NEVER_DELETE = {x.lower() for x in CORE} | {"office/agents.py", "office/orchestrator.py", "web/index.html", "requirements.txt", "server.py"}

# Cho phép agent chạy lệnh / mở ứng dụng trên máy thật. Tắt bằng OFFICE_SHELL=0 trong .env
SHELL_ON = os.getenv("OFFICE_SHELL", "1") != "0"
MAX_BACKGROUND = 5

# OFFICE_CMD_MODE=strict: run_command chỉ chạy lệnh build/test quen thuộc và cấm nối lệnh (; & | > < `).
# Mặc định "blacklist" (chặn lệnh nguy hiểm như cũ). Cả hai đều KHÔNG phải sandbox: python/npm vẫn chạy được code tùy ý.
CMD_MODE = os.getenv("OFFICE_CMD_MODE", "blacklist").strip().lower()
STRICT_ALLOW = re.compile(
    r"^\s*(go|npm|npx|yarn|pnpm|node|python3?|py|pip|pytest|tsc|vite|dotnet|flutter|dart|cargo|"
    r"git\s+(status|log|diff|add|commit|branch|show))\b", re.I)
STRICT_CHAIN = re.compile(r"[;&|><`]|\$\(")

# ---- Lệnh bị chặn. Đây là lớp chặn cơ bản, KHÔNG phải sandbox. Muốn an toàn thật: chạy trong Docker/WSL.
BLOCKED_CMD = re.compile(
    r"(\bformat\s+[a-z]:|\bdiskpart\b|\bshutdown\b|\brestart-computer\b|\bstop-computer\b|"
    r"\brm\s+-rf\s+(/|~|[a-z]:)|\brd\s+/s\b|\brmdir\s+/s\b|\bdel\s+/[sfq]|"
    r"\bremove-item\b.*-recurse|\breg\s+(delete|add)\b|\bbcdedit\b|\bnet\s+user\b|"
    r"\bcipher\s+/w|\bmkfs\b|\bdd\s+if=|"
    r"\.env\b|\.e(n(v)?)?[*?\[]|"                                   # đọc file bí mật, kể cả .e*
    r"\benviron\b|\bprintenv\b|\$env:|\bget-childitem\s+env|\bgci\s+env|^\s*set\s*$|^\s*env\s*$|"
    r"\bgit\s+(push|remote|config)\b|\b(ssh|scp|sftp|ftp|telnet|ncat|nc)\b|"
    r"\b(certutil|bitsadmin)\b|"
    r"\b(curl|wget|iwr|irm|invoke-webrequest|invoke-restmethod)\b(?!.*(localhost|127\.0\.0\.1)))", re.I)

# Script Python do agent viết: chặn đọc môi trường / file bí mật trước khi chạy
BLOCKED_PY = re.compile(r"(\.env\b|environ|getenv|dotenv|os\.system|subprocess|socket|urllib|requests|httpx|shutil\.rmtree)", re.I)

# Biến môi trường bị loại khỏi mọi tiến trình con
SECRET_ENV = re.compile(r"(KEY|TOKEN|SECRET|PASSW|PWD|CREDENTIAL|DB_|GEMINI|GOOGLE|OFFICE_)", re.I)

# Script (py/js/bat...) do agent viết rồi chạy qua run_command: quét tham chiếu tới file bí mật trước khi chạy.
# Chỉ là lớp chặn heuristic; tên file ghép chuỗi vẫn có thể lách. Biến môi trường thì đã bị loại thật sự.
SECRET_SRC = re.compile(r"\.env\b|dotenv", re.I)
SCRIPT_REF = re.compile(r"[\w./\\\-]+\.(?:py|js|mjs|cjs|ps1|bat|cmd|sh)\b", re.I)

EMIT = lambda *a, **k: None
CURRENT = {"agent": None}
_BG = []          # các tiến trình nền đã mở, để dọn khi tắt server


# ---------------------------------------------------------------- Đường dẫn an toàn
def _safe(rel: str, write: bool = False) -> Path:
    p = (ROOT / rel).resolve()
    if p != ROOT and ROOT not in p.parents:
        raise ValueError("Đường dẫn nằm ngoài thư mục dự án")
    parts = p.relative_to(ROOT).parts
    if parts and parts[0].lower() in TOP_PROTECTED:
        raise ValueError("Đường dẫn được bảo vệ")
    for part in parts:
        low = part.lower()
        if low in PROTECTED or low.startswith(PROTECTED_PREFIX):
            raise ValueError("Đường dẫn được bảo vệ")
    if write and "/".join(parts).lower() in LOCKED_LOWER:
        raise ValueError(f"{rel} là file lõi, không được sửa")
    if write and parts and parts[0].lower() == "skills":
        raise ValueError("skills/ chỉ đọc (cập nhật bằng tools/install_skills.py), agent không được ghi vào đây")
    return p


def _backup(p: Path):
    if p.is_file():
        rel = p.relative_to(ROOT).as_posix().replace("/", "__")
        shutil.copy2(p, BACKUP / f"{datetime.now():%Y%m%d_%H%M%S}_{rel}")


def _validate(p: Path, text: str):
    """Ghi xong mà sai cú pháp thì báo lỗi để hoàn tác, tránh agent làm hỏng orchestrator.py, agents.py..."""
    if p.suffix == ".py":
        compile(text, str(p), "exec")
    elif p.suffix == ".json":
        json.loads(text)


def _write_checked(p: Path, content: str):
    """Ghi file, kiểm tra cú pháp, hỏng thì khôi phục bản cũ. Trả None nếu ổn, chuỗi LỖI nếu phải hoàn tác."""
    old = p.read_bytes() if p.is_file() else None
    _backup(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    try:
        _validate(p, content)
    except Exception as e:
        if old is None:
            p.unlink(missing_ok=True)
        else:
            p.write_bytes(old)
        return f"LỖI: {p.name} sai cú pháp ({e}). Đã hoàn tác về bản cũ, hãy sửa rồi ghi lại."
    return None


def _scan_scripts(command: str, cwd: Path):
    for m in SCRIPT_REF.finditer(command):
        try:
            f = (cwd / m.group(0)).resolve()
            if f.is_file() and ROOT in f.parents and f.stat().st_size < 300_000:
                if SECRET_SRC.search(f.read_text(encoding="utf-8", errors="ignore")):
                    return m.group(0)
        except Exception:
            continue
    return None


def _clean_env() -> dict:
    return {k: v for k, v in os.environ.items() if not SECRET_ENV.search(k)}


# ---------------------------------------------------------------- Bảo vệ file lõi khỏi lệnh shell
def _snapshot() -> dict:
    snap = {}
    for name in list(LOCKED) + [".env"]:
        f = ROOT / name
        if f.is_file():
            snap[name] = f.read_bytes()
    return snap


def _restore(snap: dict) -> list:
    """Lệnh shell/script có thể ghi đè file lõi. So sánh lại sau khi chạy và khôi phục."""
    fixed = []
    for name, data in snap.items():
        f = ROOT / name
        if not f.is_file() or f.read_bytes() != data:
            f.write_bytes(data)
            fixed.append(name)
    return fixed


def _guard_note(fixed: list) -> str:
    return f"\n⚠️ Lệnh đã thay đổi file lõi {', '.join(fixed)}. Hệ thống đã KHÔI PHỤC. Không được sửa các file này." if fixed else ""


def stop_background():
    """Gọi khi tắt server: dừng mọi tiến trình nền do agent mở."""
    for pr in _BG:
        try:
            if pr.poll() is None:
                pr.terminate()
        except Exception:
            pass
    _BG.clear()


DETAIL_MAX = 6000      # số ký tự code tối đa phát kèm mỗi thao tác (để giao diện hiện code agent đang viết)


def _detail(fn, args, kwargs, result) -> dict:
    try:
        b = inspect.signature(fn).bind_partial(*args, **kwargs).arguments
    except TypeError:
        b = dict(kwargs)
    n = fn.__name__
    if n in ("write_file", "write_report"):
        return {"detail": str(b.get("content", ""))[:DETAIL_MAX]}
    if n == "edit_file":
        return {"old": str(b.get("old_text", ""))[:DETAIL_MAX // 2], "detail": str(b.get("new_text", ""))[:DETAIL_MAX // 2]}
    if n == "read_file":
        return {"detail": f"Đã đọc {len(str(result).splitlines())} dòng"}
    if n in ("run_command", "run_python", "run_safe_command"):
        return {"detail": str(result)[-1500:]}
    return {}


def _tool(fn):
    @wraps(fn)
    def inner(*args, **kwargs):
        shown = [str(a)[:60] for a in args] + [f"{k}={str(v)[:50]}" for k, v in kwargs.items()]
        target = str(kwargs.get("path") or kwargs.get("command") or kwargs.get("target")
                     or (args[0] if args else ""))
        label = f"{fn.__name__}({', '.join(shown)})"
        try:
            result = fn(*args, **kwargs)
        except Exception as e:
            result = f"LỖI: {e}"
        ok = not str(result).startswith("LỖI")
        # name/ok/target là BẰNG CHỨNG THẬT: orchestrator dùng để đối chiếu với lời agent tự báo
        extra = _detail(fn, args, kwargs, result) if ok else {"detail": str(result)[:500]}
        EMIT("tool", agent=CURRENT["agent"], msg=label if ok else f"{label} {str(result)[:100]}",
             name=fn.__name__, ok=ok, target=target, **extra)
        return result
    return inner


# ---------------------------------------------------------------- File
@_tool
def list_dir(path: str = ".") -> str:
    """Liệt kê file và thư mục. path tương đối so với thư mục dự án, ví dụ '.', 'workspace', 'uploads'."""
    p = _safe(path)
    if not p.is_dir():
        return "LỖI: không phải thư mục."
    top = p == ROOT
    items = [i for i in p.iterdir()
             if i.name.lower() not in PROTECTED and not i.name.lower().startswith(PROTECTED_PREFIX)
             and not (top and i.name.lower() in TOP_PROTECTED)]
    items.sort(key=lambda x: (x.is_file(), x.name))
    return "\n".join(("[DIR] " if i.is_dir() else "      ") + i.name for i in items) or "(trống)"


READ_MAX_LINES = 250      # mỗi lần read_file trả tối đa chừng này dòng (đọc tiếp bằng start_line)
READ_MAX_CHARS = 14000
SEARCH_SKIP_DIRS = {"node_modules", "dist", "build", "vendor", "site-packages"}


@_tool
def read_file(path: str, start_line: int = 1, max_lines: int = 250) -> str:
    """Đọc file văn bản/code. Mặc định trả tối đa 250 dòng đầu. File dài: dùng search_text để biết dòng cần đọc rồi gọi lại
    với start_line/max_lines, đừng đọc cả file lớn nếu chỉ cần một đoạn (tốn token)."""
    p = _safe(path)
    if not p.is_file():
        return "LỖI: không tìm thấy file."
    try:
        lines = p.read_text(encoding="utf-8").splitlines()
    except UnicodeDecodeError:
        return "LỖI: file nhị phân (ảnh/pdf...), không đọc được dạng chữ."
    total = len(lines)
    start = max(1, int(start_line))
    n = max(1, min(int(max_lines), READ_MAX_LINES))
    out = "\n".join(lines[start - 1:start - 1 + n])
    if len(out) > READ_MAX_CHARS:
        out = out[:READ_MAX_CHARS]
        out = out[:out.rfind("\n")] if "\n" in out else out
    shown = out.count("\n") + 1 if out else 0
    end = start - 1 + shown
    if start > 1 or end < total:
        out += f"\n[... đang hiện dòng {start}-{end}/{total}. " + \
               (f"Còn {total - end} dòng, đọc tiếp bằng start_line={end + 1}]" if end < total else "Hết file]")
    return out


@_tool
def search_text(pattern: str, path: str = ".", max_results: int = 40) -> str:
    """Tìm chuỗi hoặc regex (không phân biệt hoa thường) trong các file văn bản của dự án. Trả 'đường_dẫn:dòng: nội dung'.
    Dùng trước read_file để chỉ đọc đúng đoạn cần."""
    base = _safe(path)
    try:
        rx = re.compile(pattern, re.I)
    except re.error:
        rx = re.compile(re.escape(pattern), re.I)
    max_results = max(1, min(int(max_results), 100))
    if base.is_file():
        files = [base]
    else:
        files = []
        for dp, dns, fns in os.walk(base):
            dpp = Path(dp)
            dns[:] = [d for d in dns if d.lower() not in PROTECTED and d.lower() not in SEARCH_SKIP_DIRS
                      and not d.lower().startswith(PROTECTED_PREFIX)
                      and not (dpp == ROOT and d.lower() in TOP_PROTECTED | {"skills"})]
            files += [dpp / f for f in fns if not f.lower().startswith(PROTECTED_PREFIX)]
            if len(files) > 4000:
                break
    hits = []
    for f in files:
        try:
            rp = f.resolve()
            if ROOT not in rp.parents or rp.stat().st_size > 600_000:
                continue
            for i, line in enumerate(rp.read_text(encoding="utf-8").splitlines(), 1):
                if rx.search(line):
                    hits.append(f"{rp.relative_to(ROOT).as_posix()}:{i}: {line.strip()[:160]}")
                    if len(hits) >= max_results:
                        return "\n".join(hits) + f"\n[... đủ {max_results} kết quả, thu hẹp từ khóa hoặc path nếu cần]"
        except (OSError, UnicodeDecodeError):
            continue
    return "\n".join(hits) or "(không thấy)"


@_tool
def make_dir(path: str) -> str:
    """Tạo thư mục (kể cả thư mục cha)."""
    _safe(path, write=True).mkdir(parents=True, exist_ok=True)
    return f"Đã tạo thư mục {path}"


@_tool
def write_file(path: str, content: str) -> str:
    """Tạo mới hoặc ghi đè một file. File cũ được tự sao lưu. File .py/.json sai cú pháp sẽ bị hoàn tác. Tự tạo thư mục cha."""
    p = _safe(path, write=True)
    if not content.strip() and p.name not in EMPTY_OK:
        return "LỖI: nội dung rỗng nên không ghi (tránh làm trống file). Hãy truyền nội dung đầy đủ."
    err = _write_checked(p, content)
    return err or f"Đã ghi {path} ({len(content)} ký tự)"


@_tool
def write_report(path: str, content: str) -> str:
    """Ghi báo cáo/ghi chú dạng văn bản (ví dụ 'workspace/bao_cao.md'). Chỉ được ghi trong thư mục workspace/."""
    p = _safe(path, write=True)
    if p.relative_to(ROOT).parts[:1] != ("workspace",):
        return "LỖI: chỉ được ghi báo cáo trong thư mục workspace/."
    if not content.strip():
        return "LỖI: báo cáo rỗng nên không ghi."
    err = _write_checked(p, content)
    return err or f"Đã ghi báo cáo {path} ({len(content)} ký tự)"


@_tool
def edit_file(path: str, old_text: str, new_text: str) -> str:
    """Sửa file: thay đúng một đoạn old_text bằng new_text. old_text phải xuất hiện đúng 1 lần. Ưu tiên cách này khi sửa file có sẵn."""
    p = _safe(path, write=True)
    if not p.is_file():
        return "LỖI: không tìm thấy file."
    text = p.read_text(encoding="utf-8")
    n = text.count(old_text)
    if n != 1:
        return f"LỖI: old_text xuất hiện {n} lần, cần đúng 1 lần. Hãy đọc lại file và chọn đoạn dài hơn."
    err = _write_checked(p, text.replace(old_text, new_text))
    return err or f"Đã sửa {path}"


@_tool
def delete_path(path: str) -> str:
    """Xóa file hoặc thư mục (chuyển vào thùng rác .trash, có thể khôi phục). Không xóa được file lõi của văn phòng."""
    p = _safe(path, write=True)
    if not p.exists():
        return "LỖI: không tồn tại."
    if p == ROOT or p.relative_to(ROOT).as_posix().lower() in NEVER_DELETE | {"workspace", "uploads"}:
        return f"LỖI: {path} là file hệ thống, không được xóa."
    shutil.move(str(p), str(TRASH / f"{datetime.now():%Y%m%d_%H%M%S}_{p.name}"))
    return f"Đã chuyển {path} vào thùng rác"


@_tool
def run_python(path: str) -> str:
    """Chạy một file Python (tối đa 30 giây) và trả về kết quả hoặc lỗi."""
    p = _safe(path)
    if p.suffix != ".py" or not p.is_file():
        return "LỖI: chỉ chạy được file .py có tồn tại."
    if not SHELL_ON:
        return "LỖI: chức năng điều khiển máy đang tắt (OFFICE_SHELL=0)."
    src = p.read_text(encoding="utf-8", errors="replace")
    if BLOCKED_PY.search(src):
        return "LỖI: script chứa thao tác bị chặn (đọc môi trường/.env, mạng, subprocess). Hãy bỏ chúng."
    snap = _snapshot()
    try:
        r = subprocess.run([sys.executable, str(p)], cwd=p.parent, capture_output=True,
                           text=True, timeout=30, env=_clean_env())
        out = f"exit={r.returncode}\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}"
    except subprocess.TimeoutExpired:
        out = "LỖI: chạy quá 30 giây nên đã dừng."
    return out + _guard_note(_restore(snap))


# ------------------------------------------------------- Điều khiển máy
@_tool
def run_command(command: str, folder: str = ".", background: bool = False, timeout: int = 60) -> str:
    """Chạy một lệnh terminal (cmd trên Windows) trên máy thật, ví dụ 'go build ./cmd', 'npm install', 'git status', 'dir'.
    folder: thư mục chạy lệnh, tương đối so với thư mục dự án (mặc định '.').
    background=True: chạy nền trong cửa sổ mới, dùng cho server/tiến trình chạy lâu (go run, npm run dev...).
    timeout: số giây tối đa khi chạy thường (1-300). Trả về mã thoát và kết quả."""
    if not SHELL_ON:
        return "LỖI: chức năng điều khiển máy đang tắt (OFFICE_SHELL=0)."
    compact = re.sub(r"[\"'`^]", "", command)            # chống lách kiểu .e""nv
    if BLOCKED_CMD.search(command) or BLOCKED_CMD.search(compact):
        return "LỖI: LỆNH BỊ CHẶN vì có thể nguy hiểm. Hãy dùng cách khác."
    if CMD_MODE == "strict" and (STRICT_CHAIN.search(command) or not STRICT_ALLOW.match(command)):
        return "LỖI: chế độ strict chỉ cho lệnh build/test (go, npm, python, pytest, git status/diff...) và không nối lệnh. Dùng tham số folder thay cho cd."
    cwd = _safe(folder)
    if not cwd.is_dir():
        return "LỖI: thư mục không tồn tại."
    bad = _scan_scripts(command, cwd)
    if bad:
        return f"LỖI: script {bad} có tham chiếu tới file bí mật (.env/dotenv), không được chạy."
    env = _clean_env()
    if background:
        _BG[:] = [b for b in _BG if b.poll() is None]
        if len(_BG) >= MAX_BACKGROUND:
            return f"LỖI: đã có {MAX_BACKGROUND} tiến trình nền đang chạy, hãy dừng bớt trước."
        flags = subprocess.CREATE_NEW_CONSOLE if os.name == "nt" else 0
        proc = subprocess.Popen(command, shell=True, cwd=cwd, creationflags=flags, env=env)
        _BG.append(proc)
        return f"Đã chạy nền (PID {proc.pid}) trong cửa sổ mới."
    timeout = max(1, min(int(timeout), 300))
    full = f"chcp 65001 >nul & {command}" if os.name == "nt" else command
    snap = _snapshot()
    try:
        r = subprocess.run(full, shell=True, cwd=cwd, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout, env=env)
        out = f"exit={r.returncode}\n{r.stdout[-4000:]}\n{r.stderr[-3000:]}"
    except subprocess.TimeoutExpired:
        out = f"LỖI: quá {timeout}s nên đã dừng. Nếu là server/tiến trình chạy lâu, hãy dùng background=true."
    return out + _guard_note(_restore(snap))


# Lệnh CHỈ XEM cho Sysadmin: không cho nối lệnh, không cho đọc file, không cho ghi
SAFE_CMD = re.compile(
    r"^\s*(dir|ls|pwd|whoami|hostname|ver|systeminfo|ipconfig|ifconfig|ip\s+(a|addr|link|route)|ping|nslookup|"
    r"tracert|traceroute|netstat|tasklist|ps|df|free|uptime|python3?\s+--version|node\s+--version|"
    r"npm\s+--version|git\s+(status|log|diff|branch|show))\b", re.I)


@_tool
def run_safe_command(command: str) -> str:
    """Chạy lệnh CHỈ XEM để kiểm tra máy/mạng/dịch vụ: dir, ls, whoami, hostname, ipconfig, ping, nslookup, netstat,
    tasklist, ps, df, uptime, git status/log/diff. Không nối lệnh bằng ; & | > <."""
    if not SHELL_ON:
        return "LỖI: chức năng điều khiển máy đang tắt (OFFICE_SHELL=0)."
    if re.search(r"[;&|><`$]", command) or not SAFE_CMD.match(command) or BLOCKED_CMD.search(command):
        return "LỖI: chỉ cho phép lệnh xem thông tin đơn giản, không nối lệnh. Xem danh sách trong mô tả công cụ."
    try:
        r = subprocess.run(command, shell=True, cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=30, env=_clean_env())
    except subprocess.TimeoutExpired:
        return "LỖI: quá 30 giây nên đã dừng."
    return f"exit={r.returncode}\n{r.stdout[-4000:]}\n{r.stderr[-2000:]}"


@_tool
def open_path(target: str) -> str:
    """Mở một file/thư mục trong dự án, hoặc một địa chỉ web (http/https), bằng ứng dụng mặc định của máy."""
    if not SHELL_ON:
        return "LỖI: chức năng điều khiển máy đang tắt (OFFICE_SHELL=0)."
    if re.match(r"https?://", target, re.I):
        webbrowser.open(target)
        return f"Đã mở {target} trên trình duyệt."
    p = _safe(target)
    if not p.exists():
        return "LỖI: không tồn tại."
    if os.name == "nt":
        os.startfile(str(p))
    else:
        subprocess.Popen(["xdg-open", str(p)], env=_clean_env())
    return f"Đã mở {target}"


# ---------------------------------------------------------------- Quyền theo vai (sinh từ agents.KIND)
READ = [list_dir, read_file, search_text]
REPORT = READ + [write_report]               # chỉ đọc code + ghi báo cáo vào workspace/
WRITE = READ + [make_dir, write_file, edit_file, delete_path]
COMPUTER = [run_command, open_path]

# Tên các công cụ thật sự GHI vào file dự án, để đối chiếu bằng chứng
FILE_WRITE_TOOLS = {"write_file", "edit_file", "make_dir", "delete_path"}


def tools_for(agent_key: str):
    kind = KIND.get(agent_key)
    if kind == "dev":
        extra = [run_python] if agent_key in ("tester", "sdet") else []
        return WRITE + extra + COMPUTER
    if kind == "writer":
        return list(WRITE)
    if kind == "report":
        return list(REPORT)
    if kind == "ops":
        return REPORT + [run_safe_command]
    return []


# Kiểm tra khi nạp: mọi agent phải có quyền xác định
for _k in AGENTS:
    assert _k in KIND, f"Agent {_k} chưa có KIND"