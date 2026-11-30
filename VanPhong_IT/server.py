import base64
import threading
from pathlib import Path
from typing import List
from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
import uvicorn
from agents import AGENTS
from events import RunLog
from orchestrator import run_office

app = FastAPI()
HERE = Path(__file__).parent
UPLOADS = HERE / "uploads"
UPLOADS.mkdir(exist_ok=True)
EVENTS = []
STATE = {"running": False}
MAX_UPLOAD = 10 * 1024 * 1024


class Job(BaseModel):
    request: str
    files: List[str] = []


class Upload(BaseModel):
    name: str
    data: str  # base64


def worker(req: str, files: List[str]):
    log = RunLog()

    def on_event(type_, **data):
        EVENTS.append(log.emit(type_, **data))

    try:
        run_office(req, on_event, files)
    except Exception as e:
        on_event("final", result=f"Lỗi: {e}", msg=f"Dừng do lỗi: {e}")
    finally:
        STATE["running"] = False


@app.get("/")
def index():
    return FileResponse(HERE / "index.html")


@app.get("/api/agents")
def agents():
    return [{"key": k, "name": v["name"], "person": v.get("person", v["name"]), "emoji": v["emoji"]}
            for k, v in AGENTS.items()]


@app.post("/api/upload")
def upload(u: Upload):
    raw = base64.b64decode(u.data)
    if len(raw) > MAX_UPLOAD:
        return JSONResponse({"error": "File quá lớn (tối đa 10MB)"}, status_code=413)
    name = Path(u.name).name or "file"
    (UPLOADS / name).write_bytes(raw)
    return {"name": name, "size": len(raw)}


@app.post("/api/run")
def run(job: Job):
    if STATE["running"]:
        return JSONResponse({"error": "Văn phòng đang bận"}, status_code=409)
    STATE["running"] = True
    threading.Thread(target=worker, args=(job.request, job.files), daemon=True).start()
    return {"ok": True}


@app.get("/api/events")
def events(since: int = -1):
    if since < 0:
        return {"events": [], "next": len(EVENTS), "running": STATE["running"]}
    return {"events": EVENTS[since:], "next": len(EVENTS), "running": STATE["running"]}


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)