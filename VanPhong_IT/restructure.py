"""Sắp xếp lại thư mục dự án VanPhong_IT. Chạy MỘT lần ở thư mục gốc dự án.

  python restructure.py            xem trước (không đổi gì)
  python restructure.py --fix      đã tự kéo file vào office/, web/, tools/: chỉ vá đường dẫn và tạo file còn thiếu
  python restructure.py --apply    thực hiện (có sao lưu vào .backups/restructure_<giờ>/)

Bố cục sau khi chạy:
  server.py                 điểm vào duy nhất (python server.py)
  office/                   toàn bộ mã Python của văn phòng + paths.py (nguồn duy nhất cho đường dẫn)
  web/index.html, web/static/   giao diện
  tools/install_skills.py   công cụ cài kỹ năng
  tests/                    kiểm thử không cần mạng
  skills/ data/ logs/ uploads/ workspace/   dữ liệu chạy, giữ nguyên chỗ cũ
Script chỉ sửa đường dẫn và vài câu hướng dẫn trong prompt; không đụng logic khác. Chỗ nào không tìm thấy mẫu cần sửa
thì in cảnh báo "BỎ QUA" thay vì dừng, để bạn tự xử lý.
"""
import re
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIX = "--fix" in sys.argv                 # file đã được chuyển bằng tay: chỉ vá đường dẫn
APPLY = "--apply" in sys.argv or FIX

OFFICE = ["agents.py", "routing.py", "orchestrator.py", "workflow.py", "llm.py", "ledger.py", "events.py",
          "fs_tools.py", "style_rules.py", "skills.py", "worktree.py"]
MOVES = [(n, "office/" + n) for n in OFFICE] + [("index.html", "web/index.html"),
                                                 ("static/office_ui.js", "web/static/office_ui.js"),
                                                 ("install_skills.py", "tools/install_skills.py")]
CORE_FILES = ["server.py"] + ["office/" + n for n in ("fs_tools.py", "llm.py", "events.py", "routing.py", "ledger.py",
                                                      "style_rules.py", "workflow.py", "paths.py", "skills.py")]
log = []


def say(msg):
    log.append(msg)
    print(msg)


def rd(p: Path) -> str:
    return p.read_text(encoding="utf-8").replace("\r\n", "\n")


def wr(p: Path, s: str):
    if APPLY:
        p.write_text(s, encoding="utf-8", newline="\n")


def sub(p: Path, old, new, regex=False, count=1, required=True):
    """Thay trong file p. required=False: không thấy mẫu thì chỉ nhắc nhẹ."""
    if not p.exists():
        say(f"  BỎ QUA {p.relative_to(ROOT)}: file không có")
        return False
    s = rd(p)
    n = len(re.findall(old, s)) if regex else s.count(old)
    if n == 0:
        say(f"  {'BỎ QUA' if required else 'bỏ qua'} {p.relative_to(ROOT)}: không thấy mẫu {old[:55]!r}")
        return False
    s = re.sub(old, new, s, count=count) if regex else s.replace(old, new, count)
    wr(p, s)
    return True


PATHS_PY = '''"""Nguồn duy nhất cho đường dẫn của dự án. Mọi module import từ đây, không tự tính từ __file__."""
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent      # thư mục VanPhong_IT
OFFICE_DIR = ROOT_DIR / "office"                       # mã Python
WEB_DIR = ROOT_DIR / "web"                             # index.html và static/
STATIC_DIR = WEB_DIR / "static"
TOOLS_DIR = ROOT_DIR / "tools"
SKILLS_DIR = ROOT_DIR / "skills"                       # chỉ đọc, cài bằng tools/install_skills.py
DATA_DIR = ROOT_DIR / "data"                           # tasks.json của sổ công việc
LOG_DIR = ROOT_DIR / "logs"
UPLOAD_DIR = ROOT_DIR / "uploads"
WORKSPACE_DIR = ROOT_DIR / "workspace"                 # nơi agent tạo dự án mới
'''

CONFTEST = '''import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "office"))
'''

TEST_SMOKE = '''"""Kiểm thử nhanh, không cần mạng hay khóa API. Chạy: pytest -q"""
import paths
import agents
import routing
import style_rules
import workflow


def test_paths_exist():
    assert paths.OFFICE_DIR.is_dir() and (paths.ROOT_DIR / "server.py").is_file()
    assert (paths.WEB_DIR / "index.html").is_file()


def test_agents_consistent():
    assert set(agents.AGENTS) == set(agents.KIND)
    assert set(agents.AGENTS) <= set(agents.STAGE_OF)      # STAGE_OF có thêm dieu_phoi


def test_routing_keywords_not_greedy():
    # "những" bỏ dấu thành "nhung": không được đẩy việc thường sang firmware
    assert routing.best_for("viết báo cáo những việc đã làm", "")[0] != "firmware"
    assert routing.resolve_agent("Dũng") == "backend"


def test_style_lint():
    bad = style_rules.lint("Hơn nữa, hệ thống đóng vai trò then chốt, không chỉ nhanh mà còn mạnh mẽ.")
    assert bad and style_rules.lint("Hàm parse trả None khi chuỗi rỗng.") == []


def test_workflow_board():
    ev = []
    workflow.time.sleep = lambda s: None
    workflow.simulate(lambda t, **d: ev.append({"time": "0", "type": t, "sim": True, **d}), 4)
    t = workflow.build_board(ev)["tasks"][0]
    assert t["status"] == "done" and t["progress"] == 100 and t["reworks"] == 1
'''

GITIGNORE = """__pycache__/
.pytest_cache/
.backups/
.trash/
.env
data/
logs/
uploads/
workspace/*
!workspace/.gitkeep
skills/*
!skills/.gitkeep
"""

ENV_EXAMPLE = """GEMINI_API_KEY=            # hoặc GOOGLE_API_KEY, tùy cách google-genai đọc khóa
OFFICE_PORT=8000
OFFICE_TOKEN=              # để trống thì server tự sinh mỗi lần chạy
OFFICE_LLM_TIMEOUT=120
OFFICE_MAX_STEPS=20
OFFICE_TASK_TOKENS=300000
OFFICE_RUN_TOKENS=0
OFFICE_VERIFY=auto         # 0 = tắt nghiệm thu, 1 = luôn kiểm
OFFICE_MAX_FIX=1
OFFICE_SHELL=1
DB_SERVER=                 # SQL Server (tùy chọn)
DB_NAME=VanPhongIT
DB_USER=
DB_PASSWORD=
"""

README = """# Văn phòng IT 3D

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
"""


def main():
    say(("THỰC HIỆN" if APPLY else "XEM TRƯỚC (thêm --apply để làm thật)") + f" tại {ROOT}")
    if not (ROOT / "server.py").is_file():
        sys.exit("Chạy script này ở thư mục gốc VanPhong_IT (nơi có server.py).")
    if (ROOT / "office" / "agents.py").exists() and not FIX:
        sys.exit("Đã có office/agents.py. Nếu bạn tự kéo file vào các thư mục mới, chạy: python restructure.py --fix")

    # 1. sao lưu
    bk = ROOT / ".backups" / time.strftime("restructure_%Y%m%d_%H%M%S")
    todo = [] if FIX else [(s, d) for s, d in MOVES if (ROOT / s).exists()]
    for s, d in todo:
        say(f"  chuyển {s} -> {d}")
    for s, _ in ([] if FIX else MOVES):
        if not (ROOT / s).exists():
            say(f"  (không có {s}, bỏ qua)")
    if APPLY:
        bk.mkdir(parents=True, exist_ok=True)
        for f in [s for s, _ in todo] + ["server.py"] + (["README.md"] if (ROOT / "README.md").exists() else []):
            dst = bk / f
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / f, dst)
        say(f"  đã sao lưu vào {bk.relative_to(ROOT)}")
        for d in ("office", "web/static", "tools", "tests"):
            (ROOT / d).mkdir(parents=True, exist_ok=True)
        for s, d in todo:
            shutil.move(str(ROOT / s), str(ROOT / d))
        st = ROOT / "static"
        if st.is_dir() and not any(st.iterdir()):
            st.rmdir()
        shutil.rmtree(ROOT / "__pycache__", ignore_errors=True)

    if FIX:                                    # sao lưu các file sắp bị vá, kéo DESIGN.md ra gốc
        bk.mkdir(parents=True, exist_ok=True)
        for f in ["server.py"] + ["office/" + n for n in OFFICE] + ["tools/install_skills.py"]:
            if (ROOT / f).is_file():
                (bk / f).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / f, bk / f)
        say(f"  đã sao lưu vào {bk.relative_to(ROOT)}")
        if (ROOT / "office" / "DESIGN.md").is_file() and not (ROOT / "DESIGN.md").exists():
            shutil.move(str(ROOT / "office" / "DESIGN.md"), str(ROOT / "DESIGN.md"))
            say("  chuyển office/DESIGN.md -> DESIGN.md")
        for d in ("tests", "tools"):
            (ROOT / d).mkdir(exist_ok=True)

    # 2. file mới
    new = {"office/paths.py": PATHS_PY, ".env.example": ENV_EXAMPLE, "tests/conftest.py": CONFTEST, "tests/test_smoke.py": TEST_SMOKE,
           ".gitignore": GITIGNORE, "README.md": README, "workspace/.gitkeep": "", "skills/.gitkeep": ""}
    for rel, body in new.items():
        p = ROOT / rel
        if p.exists() and rel not in ("README.md",):
            say(f"  giữ nguyên {rel} (đã có)")
            continue
        say(f"  tạo {rel}")
        if APPLY:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(body, encoding="utf-8", newline="\n")

    # 3. sửa đường dẫn trong các file đã chuyển (mọi file trừ paths.py)
    def target(rel):          # khi xem trước thì file còn ở chỗ cũ
        return ROOT / rel if APPLY else ROOT / rel.split("/")[-1].replace("office_ui.js", "static/office_ui.js")

    say("Sửa đường dẫn:")
    gen = re.compile(r"Path\(__file__\)(?:\.resolve\(\))?\.parent(?:\.resolve\(\))?")
    for n in OFFICE:
        p = target("office/" + n)
        if not p.exists():
            continue
        s = rd(p)
        if gen.search(s) and "from paths import ROOT_DIR" not in s:
            s = gen.sub("ROOT_DIR", s)
            s, k = re.subn(r"^(from pathlib import Path[^\n]*)$", r"\1\nfrom paths import ROOT_DIR", s, count=1, flags=re.M)
            if not k:
                say(f"  CẢNH BÁO office/{n}: không thấy 'from pathlib import Path', hãy tự thêm 'from paths import ROOT_DIR'")
            wr(p, s)
            say(f"  office/{n}: đường dẫn gốc lấy từ paths.ROOT_DIR")

    # server.py (ở gốc)
    sv = ROOT / "server.py"
    s = rd(sv)
    if "_sys.path.insert" not in s:
        s = ("import sys as _sys\nfrom pathlib import Path as _P\n"
             "_sys.path.insert(0, str(_P(__file__).resolve().parent / \"office\"))   # office/ phải đứng đầu (có office/skills.py)\n") + s
        wr(sv, s)
        say("  server.py: thêm office/ vào sys.path")
    sub(sv, '(HERE / "index.html")', '(HERE / "web" / "index.html")', required=False)
    sub(sv, "(HERE / 'index.html')", "(HERE / 'web' / 'index.html')", required=False)
    sub(sv, 'HERE / "static" / Path(name).name', 'HERE / "web" / "static" / Path(name).name', required=False)

    # fs_tools: khóa theo đường dẫn tương đối
    ft = target("office/fs_tools.py")
    core = "{" + ", ".join(f'"{c}"' for c in CORE_FILES) + "}"
    sub(ft, r'(?m)^CORE = \{[^\n]*\}', lambda m: "CORE = " + core, regex=True)
    sub(ft, '{"agents.py", "orchestrator.py", "index.html", "requirements.txt"}',
        '{"office/agents.py", "office/orchestrator.py", "web/index.html", "requirements.txt", "server.py"}')
    sub(ft, "cập nhật bằng install_skills.py", "cập nhật bằng tools/install_skills.py", required=False)

    # orchestrator: câu hướng dẫn cho agent dùng đường dẫn mới
    oc = target("office/orchestrator.py")
    for a, b in [
        ("same = [f for f in files if (ROOT / Path(f).name).is_file()]",
         'same = [f for f in files if any((d / Path(f).name).is_file() for d in (ROOT, ROOT / "web", ROOT / "office"))]'),
        ("(ví dụ 'index.html')", "(ví dụ 'web/index.html' hoặc 'office/agents.py')"),
        ("SỬA TRỰC TIẾP file .py ở thư mục gốc rồi chạy py_compile", "SỬA TRỰC TIẾP file .py trong office/ rồi chạy py_compile"),
        ("SỬA TRỰC TIẾP file index.html theo đề xuất", "SỬA TRỰC TIẾP file web/index.html theo đề xuất"),
        ("(backend sửa .py, frontend sửa index.html)", "(backend sửa office/*.py, frontend sửa web/index.html)"),
        ("'sửa file index.html để thêm X'", "'sửa file web/index.html để thêm X'"),
        ("các file thật ở thư mục gốc (index.html, agents.py, ", "các file thật (web/index.html, office/agents.py, "),
        ('"orchestrator.py...). Thư mục uploads/', '"office/orchestrator.py...). Thư mục uploads/'),
        ("mã nguồn văn phòng (index.html, ", "mã nguồn văn phòng (web/index.html, "),
        ('"agents.py, orchestrator.py) sửa bằng đường dẫn như \'index.html\'. "',
         '"office/agents.py, office/orchestrator.py) sửa bằng đường dẫn như \'web/index.html\'. "'),
    ]:
        sub(oc, a, b, required=False)

    # install_skills: tìm được office/ và đổi lời hướng dẫn
    ins = target("tools/install_skills.py")
    if ins.exists():
        s = rd(ins)
        if "parent.parent / \"office\"" not in s:
            s = s.replace("from skills import", "sys.path.insert(0, str(Path(__file__).resolve().parent.parent / \"office\"))\nfrom skills import", 1)
        s = s.replace("python install_skills.py", "python tools/install_skills.py")
        wr(ins, s)
        say("  tools/install_skills.py: tìm office/ qua sys.path")

    if APPLY:
        say("\nXong. Kiểm tra: pytest -q   rồi   python server.py")
        say("Nếu skills.py hoặc worktree.py của bạn có đường dẫn tự tính khác (không dùng Path(__file__).parent), mở và đổi sang paths.ROOT_DIR.")
    else:
        say("\nChưa đổi gì. Chạy lại với --apply để thực hiện.")


main()