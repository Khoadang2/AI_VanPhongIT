"""Tải các bộ kỹ năng (hình 2, hình 3) từ GitHub về thư mục skills/.

  python tools/install_skills.py              cài các bộ có kỹ năng (bỏ qua bộ chỉ có công cụ, xem NO_SKILLS)
  python tools/install_skills.py --all        cài cả bộ chỉ có công cụ (tải thêm khoảng 170MB, không có kỹ năng nào)
  python tools/install_skills.py taste-skill  chỉ cài một bộ (có thể ghi nhiều tên)
  python tools/install_skills.py --list       xem danh sách và trạng thái

Không cần cài git: tải file zip từ codeload.github.com. Chạy lại để cập nhật (bộ cũ bị thay bằng bản mới).
Bỏ qua ảnh/video/font/pdf và file lớn hơn 2MB vì agent chỉ cần đọc chữ.
"""
import io
import os
import shutil
import stat
import sys
import urllib.request
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "office"))
from skills import GROUP, GROUP_DIRS, NO_SKILLS, SKILLS_DIR, SOURCES, folder_of

MAX_FILE = 2 * 1024 * 1024
SKIP_EXT = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".ico", ".mp4", ".mov", ".webm", ".mp3", ".wav",
            ".woff", ".woff2", ".ttf", ".otf", ".pdf", ".zip", ".gz", ".exe", ".dll", ".psd", ".docx", ".pptx", ".xlsx"}


def _long(p: Path) -> str:
    """Windows giới hạn đường dẫn 260 ký tự; tiền tố \\\\?\\ để vượt giới hạn."""
    s = str(p.resolve())
    return "\\\\?\\" + s if os.name == "nt" and not s.startswith("\\\\?\\") else s


def _rm(path: Path):
    def onerr(func, p, _):
        os.chmod(p, stat.S_IWRITE)
        func(p)
    if path.exists():
        shutil.rmtree(_long(path), onerror=onerr)


def install(name: str) -> str:
    repo = SOURCES[name][0]
    url = f"https://codeload.github.com/{repo}/zip/HEAD"
    print(f"[{name}] tải {repo} ...", flush=True)
    with urllib.request.urlopen(url, timeout=120) as r:
        data = r.read()
    SKILLS_DIR.mkdir(exist_ok=True)
    tmp = SKILLS_DIR / f".tmp_{name}"
    _rm(tmp)
    tmp.mkdir()
    ok = skipped = 0
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for info in z.infolist():
            if info.is_dir():
                continue
            parts = Path(info.filename).parts[1:]            # bỏ thư mục gốc "<repo>-<hash>/"
            if not parts or ".git" in parts or ".." in parts:
                continue
            if Path(parts[-1]).suffix.lower() in SKIP_EXT or info.file_size > MAX_FILE:
                skipped += 1
                continue
            dest = tmp.joinpath(*parts)
            try:
                os.makedirs(_long(dest.parent), exist_ok=True)
                with z.open(info) as src, open(_long(dest), "wb") as out:
                    shutil.copyfileobj(src, out)
                ok += 1
            except OSError:                                  # đường dẫn quá dài hoặc tên không hợp lệ trên Windows
                skipped += 1
    final = SKILLS_DIR / folder_of(name)                     # tools/<tên>, cost/<tên> hoặc <tên>
    final.parent.mkdir(parents=True, exist_ok=True)
    _rm(final)
    os.replace(_long(tmp), _long(final))
    return f"[{name}] xong: {ok} file, bỏ qua {skipped} (ảnh/lớn/lỗi đường dẫn)"


def migrate():
    """Bản cũ để phẳng skills/firecrawl, skills/caveman... Chuyển vào skills/tools/ và skills/cost/."""
    for name in GROUP:
        old, new = SKILLS_DIR / name, SKILLS_DIR / folder_of(name)
        if old.is_dir() and not new.exists():
            try:
                new.parent.mkdir(parents=True, exist_ok=True)
                os.replace(_long(old), _long(new))
                print(f"[{name}] đã chuyển vào skills/{folder_of(name).as_posix()}", flush=True)
            except OSError as e:
                print(f"[{name}] chưa chuyển được ({e}). Đóng thư mục đó trong VS Code rồi chạy lại.", flush=True)


def write_readme():
    titles = {"harness": "những gì nó làm trước khi gõ code", "memory": "những gì còn lại sau phiên làm việc",
              "tools": "những gì nó vượt tới ngoài terminal", "cost": "chi phí để vận hành"}
    L = ["# skills/", "", "Bộ kỹ năng thường (skills): nằm trực tiếp trong thư mục này (anthropics-skills, ui-ux-pro-max...).", ""]
    for g in GROUP_DIRS:
        L.append(f"## {g}/ ({titles[g]})")
        L += [f"- `{n}` ({SOURCES[n][0]}): {SOURCES[n][1]}" + ("  [không có SKILL.md]" if n in NO_SKILLS else "")
              for n in GROUP if GROUP[n] == g]
        L.append("")
    SKILLS_DIR.mkdir(exist_ok=True)
    (SKILLS_DIR / "README.md").write_text("\n".join(L), encoding="utf-8")


def main(argv):
    migrate()
    if "--list" in argv:
        import skills
        print(skills.status())
        return
    names = [a for a in argv if not a.startswith("-")] or [n for n in SOURCES if "--all" in argv or n not in NO_SKILLS]
    bad = [n for n in names if n not in SOURCES]
    if bad:
        print("Tên không có trong danh sách:", ", ".join(bad), "\nCác tên hợp lệ:", ", ".join(SOURCES))
        sys.exit(1)
    for n in names:
        try:
            print(install(n), flush=True)
        except Exception as e:
            print(f"[{n}] LỖI: {e}", flush=True)
    write_readme()
    import skills
    print("\n" + skills.status())
    print("\nKhởi động lại server để agent nhận kỹ năng mới.")


if __name__ == "__main__":
    main(sys.argv[1:])