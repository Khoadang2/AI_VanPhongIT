"""Mở PR cho từng agent. Phím [O] trên giao diện 3D gọi open_pr().

Mỗi lần bấm tạo một worktree mới (.worktrees/<agent>) trên nhánh mới agent/<agent>-<giờ> từ HEAD hiện tại,
nên không dồn commit của các lượt trước và không dựa vào nền cũ. Chỉ chép những file agent đã ghi VÀ khác HEAD.
Giới hạn đã biết: agent ghi thẳng vào thư mục làm việc chung, nên file chép đi là bản hiện tại của cả file,
gồm cả sửa đổi của người khác nếu hai người cùng sửa một file. Hãy xem diff trước khi merge.
Không có remote hoặc gh thì dừng ở commit cục bộ và báo rõ.
"""
import fnmatch
import os
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

from paths import ROOT_DIR

ROOT = ROOT_DIR
WT = ROOT / ".worktrees"
BLOCK = {".git", ".worktrees", ".venv", "venv", "logs", "__pycache__", ".backups", ".trash", "data", "uploads", "node_modules"}
SECRET_GLOBS = (".env*", "*.pem", "*.key", "*.pfx", "*.p12", "id_rsa*", "id_ed25519*", "*credentials*", "*secret*", "*.kdbx")
_ENV = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never"}   # không treo chờ nhập mật khẩu


def _run(cmd, cwd=ROOT, timeout=90):
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=timeout, env=_ENV)
        return r.returncode, (r.stdout + r.stderr).strip()
    except FileNotFoundError:
        return 127, f"Không tìm thấy lệnh: {cmd[0]}"
    except subprocess.TimeoutExpired:
        return 124, "Quá thời gian chờ"


def _git(*a, cwd=ROOT):
    return _run(["git", *a], cwd)


def _exclude():
    rc, p = _git("rev-parse", "--git-path", "info/exclude")
    if rc == 0:
        f = (ROOT / p).resolve()
        f.parent.mkdir(parents=True, exist_ok=True)
        old = f.read_text(encoding="utf-8") if f.exists() else ""
        if ".worktrees/" not in old:
            f.write_text(old.rstrip("\n") + "\n.worktrees/\n", encoding="utf-8")


def _blocked(parts) -> bool:
    if parts[0].lower() in BLOCK:
        return True
    return any(fnmatch.fnmatch(p.lower(), g) for p in parts for g in SECRET_GLOBS)


def _fresh_worktree(key: str, branch: str) -> Path:
    path = WT / key
    WT.mkdir(exist_ok=True)
    _exclude()
    if path.exists():
        _git("worktree", "remove", "--force", str(path))     # bỏ bản cũ để không dùng lại nền cũ
        shutil.rmtree(path, ignore_errors=True)
        _git("worktree", "prune")
    rc, out = _git("worktree", "add", "-B", branch, str(path), "HEAD")
    if rc:
        raise RuntimeError(out)
    return path


def open_pr(key: str, files: list) -> dict:
    rc, _ = _git("rev-parse", "--is-inside-work-tree")
    if rc:
        return {"ok": False, "msg": "Thư mục này chưa là git repo (chạy `git init` và commit một lần trước)."}
    if _git("rev-parse", "--verify", "HEAD")[0]:
        return {"ok": False, "msg": "Repo chưa có commit nào. Hãy commit một lần để tạo nhánh gốc."}
    if not files:
        return {"ok": False, "msg": "Agent này chưa ghi file nào trong lượt chạy gần nhất."}

    # chỉ giữ file hợp lệ và thật sự khác HEAD
    picked = []
    for rel in files:
        src = (ROOT / rel).resolve()
        if ROOT not in src.parents or not src.is_file():
            continue
        parts = src.relative_to(ROOT).parts
        if _blocked(parts):
            continue
        if not _git("status", "--porcelain", "--", str(src.relative_to(ROOT)))[1]:
            continue                                          # không đổi so với HEAD
        picked.append(src)
    if not picked:
        return {"ok": False, "msg": "Không có file nào khác bản đã commit, hoặc file nằm trong thư mục/loại bị chặn (.env, khóa, uploads...)."}

    br = f"agent/{key}-{datetime.now():%Y%m%d-%H%M%S}"
    try:
        path = _fresh_worktree(key, br)
    except RuntimeError as e:
        return {"ok": False, "msg": f"Không tạo được worktree: {e}"[:300]}
    for src in picked:
        dst = path / src.relative_to(ROOT)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)

    n = len(picked)
    _git("add", "-A", cwd=path)
    rc, out = _run(["git", "-c", f"user.name=Office {key}", "-c", f"user.email={key}@office.local",
                    "commit", "-m", f"[{key}] cập nhật {n} file từ văn phòng IT"], path)
    if rc:
        return {"ok": False, "msg": f"Commit lỗi: {out}"[:300]}
    rc, out = _git("push", "-u", "origin", br, cwd=path)
    if rc:
        why = out.splitlines()[0] if out else "không có remote"
        return {"ok": True, "pushed": False, "branch": br,
                "msg": f"Đã commit {n} file vào nhánh {br} (worktree .worktrees/{key}). Chưa push được: {why}"[:300]}
    rc, out = _run(["gh", "pr", "create", "--fill", "--head", br], path)
    last = out.splitlines()[-1] if out else ""
    if rc:
        return {"ok": True, "pushed": True, "branch": br,
                "msg": f"Đã push nhánh {br}. Chưa mở PR tự động ({last or 'thiếu gh'}); hãy mở PR từ nhánh này."[:300]}
    return {"ok": True, "pushed": True, "branch": br, "url": last, "msg": f"Đã mở PR: {last}"}