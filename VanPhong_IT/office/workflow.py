"""Bảng việc theo quy trình (Tiếp nhận -> Kế hoạch -> Nghiên cứu -> Triển khai -> Kiểm thử -> Review -> Hoàn tất).

build_board(events): dựng bảng từ chính luồng sự kiện mà giao diện 3D đang dùng, nên không cần lưu thêm gì.
"""
from agents import AGENTS, STAGES, stage_of

_WRITE_TOOLS = ("write_file", "edit_file", "write_report")
_TIMELINE = {"start", "plan", "meeting", "reassign", "task_start", "task_done", "task_error",
             "verify_pass", "verify_fail", "final"}


def _proof_free(text: str) -> str:
    return str(text or "").split("\n\n📎")[0].strip()


def _findings(text: str) -> list:
    out = []
    for line in _proof_free(text).splitlines():
        line = line.strip().lstrip("-*•0123456789.) ").strip()
        if 12 <= len(line) <= 400 and not line.lower().startswith(("việc", "kết quả", "lệnh")):
            out.append(line[:160])
    return out[:4]


def _new_task(n: int, ev: dict) -> dict:
    return {"id": f"T-{n:03d}", "title": str(ev.get("msg") or "")[:90], "priority": ev.get("priority") or "medium",
            "status": "in_progress", "created": ev.get("time", ""),
            "cards": [], "findings": [], "timeline": [], "agent": None, "reworks": 0,
            "planned": False, "finished": False, "final": "", "files": []}


def _stage_states(t: dict) -> list:
    """Trạng thái từng giai đoạn suy ra từ các thẻ việc. skipped = không có việc nào thuộc giai đoạn đó."""
    rows = []
    for key, label in STAGES:
        cards = [c for c in t["cards"] if c["stage"] == key]
        if key == "intake":
            st = "done" if t["planned"] else "active"
            who = "dieu_phoi"
        elif key == "done":
            st = "done" if t["finished"] else "pending"
            who = "dieu_phoi"
        elif not cards:
            st, who = "skipped", None
        else:
            who = cards[-1]["agent"]
            if any(c["state"] == "error" for c in cards):
                st = "error"
            elif any(c["state"] == "working" for c in cards):
                st = "active"
            elif all(c["state"] == "done" for c in cards):
                st = "done"
            else:
                st = "pending"
        rows.append({"key": key, "label": label, "state": st, "agent": who,
                     "person": AGENTS[who]["person"] if who in AGENTS else ("An" if who == "dieu_phoi" else None)})
    return rows


def build_board(events: list, running: bool = False) -> dict:
    tasks = []
    cur = None
    for ev in events:
        t = ev.get("type")
        if t == "start":
            cur = _new_task(len(tasks) + 1, ev)
            tasks.append(cur)
        if cur is None:
            continue
        ag = ev.get("agent")
        if t == "plan":
            cur["planned"] = True
            for tk in ev.get("tasks", []):
                cur["cards"].append({"agent": tk["agent"], "text": tk["task"], "state": "pending",
                                     "stage": stage_of(tk["agent"])})
        elif t == "task_add":
            cur["cards"].append({"agent": ag, "text": ev.get("task", ""), "state": "pending", "stage": stage_of(ag)})
        elif t == "task_start" and ev.get("index") is not None and ev["index"] < len(cur["cards"]):
            cur["cards"][ev["index"]]["state"] = "working"
            cur["agent"] = ag
        elif t == "task_done" and ev.get("index") is not None and ev["index"] < len(cur["cards"]):
            c = cur["cards"][ev["index"]]
            c["state"] = "done"
            if c["stage"] == "research":
                cur["findings"] += _findings(ev.get("result"))
        elif t == "task_error" and ev.get("index") is not None and ev["index"] < len(cur["cards"]):
            cur["cards"][ev["index"]]["state"] = "error"
        elif t == "verify_fail" and "sửa" in str(ev.get("msg", "")).lower():
            cur["reworks"] += 1
        elif t == "tool" and ev.get("ok") and ev.get("name") in _WRITE_TOOLS and ev.get("target"):
            path = str(ev["target"]).replace("\\", "/")
            if all(f["path"] != path for f in cur["files"]):
                cur["files"].append({"path": path, "name": path.rsplit("/", 1)[-1], "agent": ag})
        elif t == "final":
            cur["finished"] = True
            cur["final"] = str(ev.get("result") or "")[:3000]
            cur["status"] = "error" if cur["final"].startswith("Lỗi") else "done"
        if t in _TIMELINE:
            who = AGENTS[ag]["person"] if ag in AGENTS else "Điều phối"
            cur["timeline"].append({"time": ev.get("time", ""), "text": f"{who}: {ev.get('msg') or t}"[:140]})
    last = tasks[-1] if tasks else None
    for t in tasks:
        total = len(t["cards"])
        done = sum(1 for c in t["cards"] if c["state"] == "done")
        t["progress"] = 100 if t["finished"] and t["status"] == "done" else \
            (5 if not total else min(95, 8 + round(done * 87 / total)))
        t["stages"] = _stage_states(t)
        t["timeline"] = t["timeline"][-40:]
        if not t["finished"] and not (running and t is last):
            t["status"] = "interrupted"
        if t["status"] == "in_progress" and not any(c["state"] == "working" for c in t["cards"]) \
                and total and done == 0:
            t["status"] = "queued_in_run"
    tasks.reverse()                                                  # mới nhất lên đầu
    active = sum(1 for t in tasks for c in t["cards"] if c["state"] == "working")
    pending = sum(1 for t in tasks if t["status"] == "in_progress" for c in t["cards"] if c["state"] == "pending")
    return {"tasks": tasks, "running": running,
            "stats": {"agents": len(AGENTS) + 1, "active": active, "pending": pending,
                      "completed": sum(1 for t in tasks if t["status"] == "done")}}