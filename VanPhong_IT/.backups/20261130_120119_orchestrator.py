import json
import mimetypes
import re
import time
from pathlib import Path

import fs_tools
import ledger
from agents import AGENTS
from llm import call_llm

MAX_TASKS = 8
MAX_CONTEXT = 1500
ROOT = Path(__file__).parent
MAX_ATTACH_BYTES = 8 * 1024 * 1024


def _parse_json(text: str):
    text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
    return json.loads(text)


def _who(key: str) -> str:
    a = AGENTS[key]
    return f"{a.get('person', a['name'])} ({a['name']})"


def files_note(files) -> str:
    """Ghi chú về file đính kèm. File trùng tên với file thật của văn phòng thì bắt sửa file thật."""
    if not files:
        return ""
    note = ("Khách có đính kèm file (chỉ là tài liệu tham khảo, đọc bằng read_upload): "
            + ", ".join(files) + ". ")
    same = [f for f in files if (ROOT / Path(f).name).is_file()]
    if same:
        note += ("Các file sau trùng tên với file THẬT của văn phòng ở thư mục gốc: "
                 + ", ".join(same) + ". Khi cần đọc hoặc SỬA, hãy dùng file thật ở thư mục gốc "
                 "(ví dụ 'index.html'), KHÔNG sửa file đính kèm. ")
    return note


def load_attachments(files):
    """Ảnh và PDF được gửi thẳng cho Gemini. File khác để agent tự đọc bằng read_file."""
    out = []
    for name in files or []:
        got = ledger.get_file(name)
        if not got:
            continue
        data, mime = got
        mime = mime or mimetypes.guess_type(name)[0] or ""
        if (mime.startswith("image/") or mime == "application/pdf") and len(data) <= MAX_ATTACH_BYTES:
            out.append((data, mime))
    return out[:5]


def make_plan(request: str) -> list[dict]:
    roster = "\n".join(f"- {k}: {_who(k)}, {v['role']}" for k, v in AGENTS.items())
    locked = ", ".join(sorted(fs_tools.LOCKED)) or "(không có)"
    system = (
        "Bạn là Điều phối viên của một văn phòng IT. Chia yêu cầu lớn thành các việc nhỏ "
        "và giao đúng agent. Chỉ dùng agent_key có trong danh sách. Sắp xếp theo thứ tự "
        f"nên làm, tối đa {MAX_TASKS} việc, chỉ giao agent thật sự cần. "
        "Các agent lập trình có công cụ sửa file thật trong thư mục dự án, nên hãy giao việc "
        "cụ thể kiểu 'sửa file index.html để thêm X' hoặc 'tạo file workspace/Y/main.py', "
        "không giao kiểu 'viết báo cáo'. MỌI AGENT TUYỆT ĐỐI KHÔNG ĐƯỢC PHÉP VÀ CẤM ĐỌC FILE .env. "
        "Khi khách nói sửa mã nguồn của chính văn phòng IT (giao diện, agent, điều phối...), "
        "hãy giao sửa TRỰC TIẾP các file thật ở thư mục gốc (index.html, agents.py, "
        "orchestrator.py, app.py...). Thư mục uploads/ chỉ chứa tài liệu khách đính kèm, "
        "KHÔNG phải nơi sửa code. "
        f"File bị khóa, không sửa được: {locked}. "
        "Agent lập trình, database, DevOps, QA còn điều khiển được máy thật qua terminal "
        "(chạy lệnh như 'go build', 'npm install', 'git status', mở file hoặc trang web), "
        "nên có thể giao việc kiểu 'chạy go build trong workspace/X và báo kết quả'. "
        "Các agent còn lại (BA, PM, kiến trúc, UX, review, bảo mật) chỉ đọc code và ghi báo cáo "
        "vào workspace/. "
        "Mô tả mỗi việc NGẮN GỌN dưới 100 ký tự vì nó hiện trên nhãn nhân viên. "
        'Chỉ trả về JSON dạng: {"tasks":[{"agent":"<agent_key>","task":"<việc cụ thể>"}]}\n\n'
        f"Danh sách agent:\n{roster}"
    )
    data = _parse_json(call_llm(system, f"Yêu cầu: {request}", json_mode=True))
    tasks = [t for t in data.get("tasks", []) if t.get("agent") in AGENTS]
    return tasks[:MAX_TASKS]


def run_task(agent_key: str, task: str, request: str, previous: list[dict],
             files=None) -> str:
    agent = AGENTS[agent_key]
    context = "\n\n".join(
        f"[{_who(p['agent'])}]\n{p['result'][:MAX_CONTEXT]}" for p in previous
    ) or "(chưa có)"
    toolset = fs_tools.tools_for(agent_key)
    fs_tools.CURRENT["agent"] = agent_key
    names = {t.__name__ for t in toolset}

    note = ""
    if toolset:
        note = (
            "\n\nBạn có công cụ thao tác file trong thư mục dự án VanPhong_IT. "
            "Hãy SỬA TRỰC TIẾP file thật bằng công cụ, đừng chỉ dán code vào câu trả lời. "
            "Dự án mới đặt trong 'workspace/<tên>/'. Mã nguồn văn phòng (index.html, agents.py, "
            "orchestrator.py, app.py) sửa trực tiếp bằng đường dẫn như 'index.html'. "
            f"Các file bị khóa, không sửa được: {', '.join(sorted(fs_tools.LOCKED)) or '(không có)'}. "
            "Trước khi sửa file có sẵn hãy đọc nó, rồi dùng edit_file cho thay đổi nhỏ. "
        )
        if "write_file" not in names:
            note += ("Bạn chỉ được ĐỌC code; nếu cần lưu báo cáo thì dùng write_report "
                     "với đường dẫn trong 'workspace/'. ")
        if "run_command" in names:
            note += (
                "Bạn điều khiển được máy thật: run_command chạy lệnh terminal (build, test, "
                "git, npm, go...; dùng background=true cho server chạy lâu), open_path mở file "
                "hoặc trang web. Chạy lệnh để kiểm tra kết quả thật rồi báo lại, không đoán. "
                "Không chạy lệnh xóa hàng loạt hay đụng đến ngoài thư mục dự án nếu khách không yêu cầu. "
            )
        note += "Cuối cùng tóm tắt 2-3 dòng: file nào đã tạo hoặc sửa, lệnh nào đã chạy."
    fn = files_note(files)
    if fn:
        note += "\n\n" + fn + "Ảnh và PDF bạn đã được xem trực tiếp. File văn bản thì đọc bằng read_upload('<tên>')."
    prompt = (
        f"Yêu cầu gốc của khách: {request}\n\n"
        f"Kết quả các đồng nghiệp đã làm:\n{context}\n\n"
        f"Việc được giao cho bạn: {task}{note}\n\n"
        "Hãy hoàn thành việc này, trả lời bằng tiếng Việt, ngắn gọn và đúng trọng tâm."
    )
    system = f"Tên bạn là {agent.get('person', agent['name'])}. {agent['prompt']}"
    return call_llm(system, prompt, tools=toolset or None,
                    attachments=load_attachments(files))


def synthesize(request: str, results: list[dict]) -> str:
    body = "\n\n".join(
        f"## {_who(r['agent'])}\nViệc: {r['task']}\n{r['result']}" for r in results
    )
    system = (
        "Bạn là Điều phối viên. Tóm tắt NGẮN GỌN (tối đa 10 dòng) kết quả của cả nhóm: "
        "đã làm gì (ai làm), file nào đã tạo hoặc sửa, lệnh nào đã chạy, việc cần làm tiếp. "
        "Trả lời bằng tiếng Việt."
    )
    return call_llm(system, f"Yêu cầu gốc: {request}\n\nKết quả nhóm:\n{body}")


def _execute(request: str, plan: list[dict], ids: list[int], on_event, files) -> str:
    on_event("plan", tasks=plan, msg=f"Đã chia thành {len(plan)} việc")
    results = []
    for i, t in enumerate(plan):
        ledger.update(ids[i], status="working")
        on_event("task_start", agent=t["agent"], index=i, task=t["task"], task_id=ids[i], msg=t["task"])
        t0 = time.time()
        try:
            out = run_task(t["agent"], t["task"], request, results, files)
            secs = round(time.time() - t0, 1)
            ledger.update(ids[i], status="done", result=out[:600], secs=secs)
            on_event("task_done", agent=t["agent"], index=i, task_id=ids[i], result=out,
                     secs=secs, msg=f"Xong sau {secs}s")
        except Exception as e:
            out = f"(Lỗi: {e})"
            ledger.update(ids[i], status="error", result=str(e)[:300])
            on_event("task_error", agent=t["agent"], index=i, task_id=ids[i], msg=str(e))
        results.append({**t, "result": out})

    on_event("synthesizing", agent="dieu_phoi", msg="Điều phối đang tổng hợp...")
    final = synthesize(request, results)
    on_event("final", result=final, msg="Hoàn thành")
    return final


def run_office(request: str, on_event, files=None) -> str:
    fs_tools.EMIT = on_event
    files = files or []

    on_event("start", msg=request)
    on_event("planning", agent="dieu_phoi", msg="Điều phối đang chia việc...")
    full_request = request
    if files:
        full_request += "\n\n(" + files_note(files).strip() + ")"
    plan = make_plan(full_request)
    ids = [ledger.add(request, t["agent"], t["task"]) for t in plan]   # ghi sổ trước khi làm
    return _execute(request, plan, ids, on_event, files)


def run_pending(on_event) -> str:
    """Làm tiếp các việc chưa hoàn thành (dở, lỗi, bị gián đoạn) trong sổ công việc."""
    fs_tools.EMIT = on_event
    todo = [t for t in ledger.unfinished() if t["agent"] in AGENTS][:MAX_TASKS]
    request = "Làm tiếp việc dở: " + "; ".join(dict.fromkeys(t["request"] for t in todo))[:300]
    on_event("start", msg=request)
    if not todo:
        on_event("final", result="Không còn việc dở.", msg="Không còn việc dở")
        return "Không còn việc dở."
    plan = [{"agent": t["agent"], "task": t["task"]} for t in todo]
    return _execute(request, plan, [t["id"] for t in todo], on_event, [])