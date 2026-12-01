import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parent / "office"))   # office/ phải đứng đầu (có office/skills.py)
import atexit
import base64
import binascii
import hmac
import json
import fnmatch
import os
import re
import secrets
import threading
from pathlib import Path
from datetime import datetime
from typing import List, Optional

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from pydantic import BaseModel

import fs_tools
import ledger
import llm
import skills
import worktree
import workflow
from paths import ROOT_DIR
from agents import AGENTS, KIND
from events import RunLog
from orchestrator import run_office

HERE = Path(__file__).parent
UPLOADS = HERE / "uploads"
UPLOADS.mkdir(exist_ok=True)

HOST = "127.0.0.1"
PORT = int(os.getenv("OFFICE_PORT", "8000"))
# Token do server tự sinh mỗi lần chạy (hoặc đặt OFFICE_TOKEN trong .env). Trang index.html nhận token qua
# đoạn script server chèn vào, nên người dùng không phải gõ gì. Trang web lạ không đọc được token này.
BOOT = secrets.token_hex(4)      # đổi mỗi lần server khởi động lại
TOKEN = os.getenv("OFFICE_TOKEN") or secrets.token_urlsafe(24)
ALLOWED_HOSTS = {f"127.0.0.1:{PORT}", f"localhost:{PORT}"}
ALLOWED_ORIGINS = {f"http://{h}" for h in ALLOWED_HOSTS}

MAX_UPLOAD = 10 * 1024 * 1024
MAX_REQUEST_CHARS = 4000
MAX_EVENTS = 5000

app = FastAPI()
BOARD = {"disk": True}              # cho phép dựng bảng từ logs/ khi EVENTS trống
EVENTS = []                      # chỉ giữ MAX_EVENTS sự kiện mới nhất
BASE = {"n": 0}                  # số sự kiện đã bị bỏ, để chỉ số "since" của giao diện vẫn đúng
EV_LOCK = threading.Lock()
RUN_LOCK = threading.Lock()      # khóa thật sự: hai yêu cầu sát nhau không thể cùng chạy
STATE = {"running": False}
QUEUE = []                       # việc xếp hàng chờ khi văn phòng đang bận
MAX_QUEUE = 10
PRIORITIES = ("low", "medium", "high", "critical")
PRIO = {}                        # request -> mức ưu tiên, lấy ra khi lượt chạy bắt đầu
Q_SEQ = {"n": 0}                 # mã tăng dần cho mỗi việc xếp hàng


class Job(BaseModel):
    request: str
    files: List[str] = []
    priority: str = "medium"      # low | medium | high | critical, hiện trên bảng việc


class Upload(BaseModel):
    name: str
    data: str  # base64


# ------------------------------------------------------------------ Bảo vệ API
@app.middleware("http")
async def guard(request: Request, call_next):
    if request.headers.get("host", "") not in ALLOWED_HOSTS:          # chặn DNS rebinding
        return JSONResponse({"error": "Host không hợp lệ"}, status_code=403)
    if request.url.path.startswith("/api/"):
        origin = request.headers.get("origin")
        if origin and origin not in ALLOWED_ORIGINS:                   # chặn trang lạ gọi chéo (CSRF)
            return JSONResponse({"error": "Origin không hợp lệ"}, status_code=403)
        sent = request.headers.get("x-office-token", "")
        if not hmac.compare_digest(sent.encode(), TOKEN.encode()):
            return JSONResponse({"error": "Thiếu hoặc sai token"}, status_code=401)
    return await call_next(request)


def _page() -> HTMLResponse:
    html = (HERE / "web" / "index.html").read_text(encoding="utf-8")
    inject = ("<script>(function(){var T=" + repr(TOKEN) + ",f=window.fetch;"
              "window.fetch=function(u,o){o=o||{};if(typeof u==='string'&&u.indexOf('/api/')===0){"
              "o.headers=Object.assign({},o.headers||{},{'X-Office-Token':T})}return f.call(this,u,o)}})();</script>")
    html = html.replace("<head>", "<head>" + inject, 1) if "<head>" in html else inject + html
    return HTMLResponse(html, headers={"Cache-Control": "no-store"})


@app.get("/")
def index():
    return _page()


@app.get("/3d")
def office3d():
    return _page()               # phòng 3D nằm trong index.html (không có office3d.html)


@app.get("/api/agents")
def agents():
    return [{"key": k, "name": v["name"], "person": v.get("person", v["name"]), "emoji": v["emoji"],
             "kind": KIND.get(k)} for k, v in AGENTS.items()]


@app.get("/api/skills")
def skills_list():
    """Các bộ kỹ năng đã cài trong skills/ (cài bằng: python install_skills.py)."""
    try:
        rows = skills.summary()
        return {"installed": sum(r["count"] for r in rows), "on": skills.ON, "sources": rows}
    except Exception as e:
        return JSONResponse({"error": f"Không đọc được kỹ năng: {e}"}, status_code=500)


@app.post("/api/upload")
def upload(u: Upload):
    if len(u.data) > MAX_UPLOAD * 4 // 3 + 16:                  # kiểm tra TRƯỚC khi giải mã
        return JSONResponse({"error": "File quá lớn (tối đa 10MB)"}, status_code=413)
    try:
        raw = base64.b64decode(u.data, validate=True)
    except (binascii.Error, ValueError):
        return JSONResponse({"error": "Dữ liệu base64 không hợp lệ"}, status_code=400)
    if len(raw) > MAX_UPLOAD:
        return JSONResponse({"error": "File quá lớn (tối đa 10MB)"}, status_code=413)
    name = Path(u.name).name or "file"
    if name.lower().startswith(".env"):
        return JSONResponse({"error": "Tên file không được phép"}, status_code=400)
    (UPLOADS / name).write_bytes(raw)                           # agent đọc file từ uploads/
    if ledger.SQL_ON:                                           # có SQL Server thì lưu thêm một bản
        try:
            ledger.save_file(name, raw)
        except Exception as e:
            print("Không lưu được file vào SQL:", e, flush=True)
    return {"name": name, "size": len(raw)}


# ------------------------------------------------------------------ Chạy việc
def _push(ev: dict):
    with EV_LOCK:
        EVENTS.append(ev)
        extra = len(EVENTS) - MAX_EVENTS
        if extra > 0:
            del EVENTS[:extra]
            BASE["n"] += extra


def worker(req: str, files: List[str], plan=None):
    log = RunLog()
    task_ids = {}
    run_id = None
    try:
        run_id = ledger.run_start(req, files)
    except Exception as e:
        print("Không ghi được lượt chạy vào SQL:", e, flush=True)                # chỉ số việc -> mã trong sổ công việc

    def track(type_, data):
        """Ghi sổ công việc (ledger). Lỗi sổ không được làm hỏng lượt chạy."""
        if type_ == "plan":
            for i, t in enumerate(data["tasks"]):
                task_ids[i] = ledger.add(req, t["agent"], t["task"], run_id)
        elif type_ == "task_add":                       # việc thêm trong lúc chạy (vòng nghiệm thu, sửa lỗi)
            task_ids[data["index"]] = ledger.add(req, data["agent"], data["task"], run_id)
        elif type_ == "task_start" and data.get("index") in task_ids:
            ledger.update(task_ids[data["index"]], status="working")
        elif type_ == "task_done" and data.get("index") in task_ids:
            ledger.update(task_ids[data["index"]], status="done",
                          result=(data.get("result") or "")[:4000], secs=data.get("secs"))
        elif type_ == "task_error" and data.get("index") in task_ids:
            ledger.update(task_ids[data["index"]], status="error",
                          result=(data.get("result") or data.get("msg") or "")[:4000])

    def on_event(type_, **data):
        if type_ == "start":
            data["priority"] = PRIO.pop(req, "medium")
        ev = log.emit(type_, **data)
        _push(ev)
        try:
            ledger.log_event(run_id, ev)
            if type_ == "final":
                res = str(data.get("result") or "")
                ledger.run_finish(run_id, "error" if res.startswith("Lỗi") else "done", res)
            track(type_, data)
        except Exception as e:
            print("Sổ công việc lỗi:", e, flush=True)

    try:
        run_office(req, on_event, files, plan)
    except Exception as e:
        on_event("final", result=f"Lỗi: {e}", msg=f"Dừng do lỗi: {e}")


def runner(req: str, files: List[str], plan=None):
    """Chạy việc hiện tại, xong thì lấy việc kế tiếp trong hàng đợi; hết hàng đợi mới nhả trạng thái bận."""
    while True:
        try:
            worker(req, files, plan)
        except Exception as e:
            print("Lượt chạy lỗi:", e, flush=True)
        with RUN_LOCK:
            if QUEUE:
                nxt = QUEUE.pop(0)
                req, files, plan = nxt["request"], nxt["files"], nxt.get("plan")
            else:
                STATE["running"] = False
                return


@app.post("/api/run")
def run(job: Job):
    request = job.request.strip()
    if not request:
        return JSONResponse({"error": "Yêu cầu trống"}, status_code=400)
    if len(request) > MAX_REQUEST_CHARS:
        return JSONResponse({"error": f"Yêu cầu quá dài (tối đa {MAX_REQUEST_CHARS} ký tự)"}, status_code=413)
    files = [Path(f).name for f in job.files][:10]
    PRIO[request] = job.priority if job.priority in PRIORITIES else "medium"
    with RUN_LOCK:
        if STATE["running"]:
            if len(QUEUE) >= MAX_QUEUE:
                return JSONResponse({"error": f"Hàng đợi đầy (tối đa {MAX_QUEUE} việc)"}, status_code=409)
            Q_SEQ["n"] += 1
            QUEUE.append({"id": Q_SEQ["n"], "request": request, "files": files,
                          "time": datetime.now().strftime("%H:%M")})
            return {"ok": True, "queued": len(QUEUE)}
        STATE["running"] = True
    threading.Thread(target=runner, args=(request, files), daemon=True).start()
    return {"ok": True, "queued": 0}


class Resume(BaseModel):
    ids: List[int] = []          # trống = tiếp tục mọi việc dở


@app.post("/api/resume")
def resume(r: Resume):
    """Làm tiếp các việc dở (pending/error/interrupted) trong sổ công việc, đúng người đã được giao."""
    if not r.ids and STATE["running"]:
        pass
    ts = [t for t in ledger.load() if t["status"] in ledger.UNFINISHED and (not r.ids or t["id"] in r.ids)]
    if not ts:
        return JSONResponse({"error": "Không có việc dở nào để tiếp tục"}, status_code=404)
    from orchestrator import _merge
    plan = _merge([{"agent": t["agent"], "task": t["task"]} for t in ts])
    agents_in = {p["agent"] for p in plan}
    orig = next((t["request"] for t in reversed(ts) if t.get("request")), "")
    request = ("TIẾP TỤC việc bị gián đoạn lần trước. Yêu cầu gốc: " + orig +
               ". Hãy đọc file hiện trạng, chỉ làm nốt phần còn thiếu, không làm lại từ đầu.")[:MAX_REQUEST_CHARS]
    with RUN_LOCK:
        if STATE["running"]:
            if len(QUEUE) >= MAX_QUEUE:
                return JSONResponse({"error": f"Hàng đợi đầy (tối đa {MAX_QUEUE} việc)"}, status_code=409)
            Q_SEQ["n"] += 1
            QUEUE.append({"id": Q_SEQ["n"], "request": request, "files": [], "plan": plan,
                          "time": datetime.now().strftime("%H:%M")})
            queued = len(QUEUE)
        else:
            STATE["running"] = True
            queued = 0
    for t in ts:                                    # việc cũ đã được giao lại, bỏ khỏi danh sách dở
        if t["agent"] in agents_in:
            ledger.update(t["id"], status="superseded")
    if not queued:
        threading.Thread(target=runner, args=(request, [], plan), daemon=True).start()
    return {"ok": True, "queued": queued, "count": len(plan)}


def _last_run_from_disk() -> list:
    """Server vừa khởi động lại (EVENTS trống): đọc lại lượt chạy gần nhất từ logs/run_*.jsonl."""
    try:
        files = sorted((HERE / "logs").glob("run_*.jsonl"))
        if not files:
            return []
        out = []
        for line in files[-1].read_text(encoding="utf-8").splitlines():
            try:
                out.append(json.loads(line))
            except ValueError:
                pass
        return out
    except OSError:
        return []


@app.get("/api/tasks")
def tasks():
    """Sổ công việc (SQL Server hoặc data/tasks.json): giữ nguyên khi tải lại trang hay khởi động lại server."""
    try:
        return ledger.load()[-300:]
    except Exception as e:
        return JSONResponse({"error": f"Không đọc được sổ công việc: {e}"}, status_code=500)


class QueueEdit(BaseModel):
    request: Optional[str] = None     # nội dung mới
    top: bool = False                 # đưa lên đầu hàng đợi


@app.get("/api/queue")
def queue_list():
    with RUN_LOCK:
        return [dict(q) for q in QUEUE]


@app.patch("/api/queue/{qid}")
def queue_edit(qid: int, e: QueueEdit):
    with RUN_LOCK:
        it = next((q for q in QUEUE if q["id"] == qid), None)
        if it is None:
            return JSONResponse({"error": "Việc này đã bắt đầu chạy hoặc đã bị xóa"}, status_code=404)
        if e.request is not None:
            text = e.request.strip()
            if not text:
                return JSONResponse({"error": "Yêu cầu trống"}, status_code=400)
            if len(text) > MAX_REQUEST_CHARS:
                return JSONResponse({"error": f"Yêu cầu quá dài (tối đa {MAX_REQUEST_CHARS} ký tự)"}, status_code=413)
            it["request"] = text
        if e.top:
            QUEUE.remove(it)
            QUEUE.insert(0, it)
    return {"ok": True}


@app.delete("/api/queue/{qid}")
def queue_delete(qid: int):
    with RUN_LOCK:
        it = next((q for q in QUEUE if q["id"] == qid), None)
        if it is None:
            return JSONResponse({"error": "Việc này đã bắt đầu chạy hoặc đã bị xóa"}, status_code=404)
        QUEUE.remove(it)
    return {"ok": True}


@app.delete("/api/queue")
def queue_clear():
    with RUN_LOCK:
        n = len(QUEUE)
        QUEUE.clear()
    return {"ok": True, "removed": n}


def _ver() -> str:
    """Phiên bản giao diện: đổi khi server khởi động lại hoặc index.html bị sửa. Trang thấy đổi thì tự tải lại."""
    try:
        return f"{BOOT}-{(HERE / 'web' / 'index.html').stat().st_mtime_ns}"
    except OSError:
        return BOOT


@app.get("/api/tokens")
def tokens():
    return llm.usage_by()


@app.post("/api/pr/{key}")
def open_pr(key: str):
    """Phím [O] trên giao diện 3D: đưa file agent này đã ghi trong lượt chạy gần nhất vào worktree riêng, commit, push, mở PR."""
    if key not in AGENTS:
        return JSONResponse({"error": "Không có agent này"}, status_code=404)
    with EV_LOCK:
        ev = list(EVENTS)
    start = 0
    for i in range(len(ev) - 1, -1, -1):
        if ev[i].get("type") == "start":
            start = i
            break
    files = []
    for e in ev[start:]:
        if e.get("type") == "tool" and e.get("agent") == key and e.get("ok") \
           and e.get("name") in ("write_file", "edit_file", "write_report") and e.get("target") \
           and e["target"] not in files:
            files.append(e["target"])
    return worktree.open_pr(key, files)



# ------------------------------------------------------------------ Bảng việc theo quy trình
@app.get("/static/{name}")
def static_file(name: str):
    p = HERE / "web" / "static" / Path(name).name          # chỉ phục vụ file nằm thẳng trong static/
    if not p.is_file():
        return JSONResponse({"error": "Không có file"}, status_code=404)
    return FileResponse(p, headers={"Cache-Control": "no-store"})


@app.get("/api/board")
def board():
    with EV_LOCK:
        ev = list(EVENTS)
    if not ev and BOARD["disk"]:
        ev = _last_run_from_disk()          # server vừa khởi động lại: dựng lại bảng từ lượt chạy gần nhất trong logs/
    return workflow.build_board(ev, STATE["running"])


_SECRET = (".env*", "*.pem", "*.key", "*.pfx", "id_rsa*", "*credentials*", "*secret*")
_LINK = re.compile(r"<link\b[^>]*\brel=[\"']stylesheet[\"'][^>]*>", re.I)
_SCRIPT = re.compile(r"<script\b[^>]*\bsrc=[\"']([^\"']+)[\"'][^>]*>\s*</script>", re.I)
_HREF = re.compile(r"\bhref=[\"']([^\"']+)[\"']", re.I)


def _local_text(base: Path, ref: str):
    """Nội dung file tương đối nằm trong workspace, hoặc None (link ngoài, vượt thư mục, quá lớn)."""
    if re.match(r"^(?:[a-z][a-z0-9+.-]*:|//)", ref, re.I):
        return None
    q = (base / ref.split("?")[0].split("#")[0]).resolve()
    try:
        fs_tools._safe(q.relative_to(ROOT_DIR).as_posix())       # cùng luật bảo vệ với công cụ của agent
    except ValueError:
        return None
    if not q.is_file() or q.stat().st_size > 400_000:
        return None
    try:
        return q.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return None


def _inline_assets(html: str, base: Path) -> str:
    """Nhúng css/js tương đối vào trang để chạy thử trong khung cách ly (khung không tải được file ngoài)."""
    def css(m):
        h = _HREF.search(m.group(0))
        t = _local_text(base, h.group(1)) if h else None
        return f"<style>{t}</style>" if t is not None else m.group(0)

    def js(m):
        t = _local_text(base, m.group(1))
        return "<script>" + t.replace("</script", "<\\/script") + "</script>" if t is not None else m.group(0)

    return _SCRIPT.sub(js, _LINK.sub(css, html))


@app.get("/api/file")
def read_product(path: str, bundle: bool = False):
    """Đọc file sản phẩm agent đã tạo. Dùng đúng luật đường dẫn của fs_tools (agent ghi được ở đâu thì xem được ở đó,
    trừ thư mục bảo vệ như .env, .git, logs, data). Chỉ file văn bản."""
    try:
        p = fs_tools._safe(path)
    except (OSError, ValueError) as e:
        return JSONResponse({"error": str(e) or "Đường dẫn không hợp lệ"}, status_code=403)
    if not p.is_file():
        return JSONResponse({"error": "File không còn tồn tại (có thể đã bị xóa hoặc đổi tên)"}, status_code=404)
    if any(fnmatch.fnmatch(part.lower(), g) for part in p.relative_to(ROOT_DIR).parts for g in _SECRET):
        return JSONResponse({"error": "File nhạy cảm, không hiển thị"}, status_code=403)
    if p.stat().st_size > 400_000:
        return JSONResponse({"error": "File quá lớn để xem trên giao diện"}, status_code=413)
    try:
        text = p.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return JSONResponse({"error": "Không phải file văn bản"}, status_code=415)
    if bundle and p.suffix.lower() in (".html", ".htm"):
        text = _inline_assets(text, p.parent)
    return {"path": p.relative_to(ROOT_DIR).as_posix(), "name": p.name, "size": p.stat().st_size, "text": text}


class RunFile(BaseModel):
    path: str


@app.post("/api/run_file")
def run_product(j: RunFile):
    """Nút 'Chạy' trên giao diện: chạy một file .py agent đã tạo bằng đúng hàm run_python (tối đa 30 giây,
    lọc biến bí mật, chặn mạng/subprocess, tự hoàn tác thay đổi file). Không chạy khi agent đang làm việc,
    vì bước hoàn tác của run_python có thể xóa nhầm file agent vừa ghi."""
    if STATE["running"]:
        return JSONResponse({"error": "Agent đang làm việc, chạy thử sau khi xong"}, status_code=409)
    try:
        p = fs_tools._safe(j.path)
    except (OSError, ValueError) as e:
        return JSONResponse({"error": str(e) or "Đường dẫn không hợp lệ"}, status_code=403)
    rel = p.relative_to(ROOT_DIR).as_posix()
    out = fs_tools.run_python.__wrapped__(rel)         # bản không phát sự kiện, không gắn vào lượt chạy cũ
    return {"path": rel, "output": out}


@app.post("/api/board/reset")
def board_reset():
    if STATE["running"]:
        return JSONResponse({"error": "Đang chạy, đợi xong rồi đặt lại"}, status_code=409)
    with EV_LOCK:
        BASE["n"] += len(EVENTS)
        EVENTS.clear()
    BOARD["disk"] = False                    # đã đặt lại thì không nạp lại lượt cũ từ đĩa
    return {"ok": True}


@app.get("/api/events")
def events(since: int = -1):
    with EV_LOCK:
        total = BASE["n"] + len(EVENTS)
        if since == -2:                      # trang vừa mở/tải lại: lấy toàn bộ lượt chạy gần nhất để dựng lại giao diện
            if EVENTS:
                idx = 0
                for i in range(len(EVENTS) - 1, -1, -1):
                    if EVENTS[i].get("type") == "start":
                        idx = i
                        break
                return {"events": EVENTS[idx:], "next": total, "running": STATE["running"], "queued": len(QUEUE), "ver": _ver()}
            return {"events": _last_run_from_disk(), "next": total, "running": STATE["running"], "queued": len(QUEUE), "ver": _ver()}
        if since < 0:
            return {"events": [], "next": total, "running": STATE["running"], "queued": len(QUEUE), "ver": _ver()}
        start = max(since - BASE["n"], 0)
        return {"events": EVENTS[start:], "next": total, "running": STATE["running"], "queued": len(QUEUE), "ver": _ver()}


atexit.register(fs_tools.stop_background)     # tắt server thì dừng các tiến trình nền do agent mở

if __name__ == "__main__":
    try:
        ledger.mark_interrupted()             # việc đang dở lần trước thành 'interrupted'
    except Exception as e:
        print("Không đọc được sổ công việc:", e, flush=True)
    print(f"Văn phòng IT chạy tại http://localhost:{PORT}  (token tự chèn vào trang, không cần gõ)", flush=True)
    uvicorn.run(app, host=HOST, port=PORT)