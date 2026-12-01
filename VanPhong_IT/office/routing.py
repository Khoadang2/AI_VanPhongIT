"""Định tuyến việc: bảo đảm mỗi nhiệm vụ rơi đúng thành viên.

Điều phối (Gemini) chỉ ĐỀ XUẤT. File này kiểm tra lại bằng luật cố định, không tốn token:
  1. agent_key lạ hoặc ghi tên người ("Dũng", "Backend Developer") thì quy về key đúng.
  2. Việc cần GHI FILE thì chỉ được rơi vào agent có công cụ ghi (dev, writer).
  3. Agent được giao mà chuyên môn kém hẳn người khác thì chuyển cho người khớp hơn.
  4. Khách nói đích danh ("giao cho Dũng", "nhờ Bảo") thì ưu tiên đúng người đó, nếu họ làm được.
Mọi thay đổi đều trả về dạng câu chữ để hiện trên giao diện.
"""
import re
import unicodedata

from agents import AGENTS, KEYWORDS, KIND, PRIORITY, can_write

SWITCH_MARGIN = 6      # người khác phải hơn ít nhất 2 từ khóa chuyên môn mới đổi khi agent hiện tại có khớp một phần
DEFAULT_REPORT = "ba"  # việc không ghi file, không từ khóa nào khớp, agent lạ


# ------------------------------------------------------------------ tiện ích văn bản
def norm(text) -> str:
    """Chữ thường, bỏ dấu tiếng Việt."""
    t = unicodedata.normalize("NFD", str(text).lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return t.replace("đ", "d")


def _has(text: str, kw: str) -> bool:
    return re.search(r"(?<![a-z0-9])" + re.escape(kw) + r"(?![a-z0-9])", text) is not None


def _prio(key: str) -> int:
    return PRIORITY.index(key) if key in PRIORITY else 99


def person(key: str) -> str:
    a = AGENTS[key]
    return f"{a.get('person', a['name'])} ({a['name']})"


# ------------------------------------------------------------------ nhận diện agent
def _alias_map() -> dict:
    m = {}
    for k, a in AGENTS.items():
        for alias in (k, k.replace("_", " "), a.get("person", ""), a["name"]):
            if alias:
                m[norm(alias).strip()] = k
    return m


_ALIASES = _alias_map()


def resolve_agent(value):
    """'backend', 'Dũng', 'Backend Developer' đều trả về 'backend'. Không nhận ra thì trả None."""
    if value is None:
        return None
    v = str(value)
    if v in AGENTS:
        return v
    return _ALIASES.get(norm(v).strip())


# ------------------------------------------------------------------ nhận diện loại việc
_WRITE_VERB = re.compile(
    r"(?<![a-z0-9])(sua|tao|viet|them|cap nhat|xay dung|refactor|fix|cai dat|implement|"
    r"lap trinh|toi uu|build|chuyen doi|doi ten|bo sung|hoan thien)(?![a-z0-9])")
_WRITE_OBJ = re.compile(
    r"(?<![a-z0-9])(file|code|ma nguon|script|ham|class|api|endpoint|giao dien|trang web|website|component|"
    r"module|dockerfile|migration|schema|test|unit test|readme|tai lieu|html|css|jsx|tsx|sql|"
    r"yml|yaml|app|ung dung|form|bang du lieu|docker)(?![a-z0-9])")
_FILE_EXT = re.compile(r"[\w/\\\-]+\.(html|css|js|jsx|ts|tsx|py|go|sql|json|ya?ml|md|java|kt|swift|dart|sh|bat|toml|txt)\b")
_READ_ONLY_HINT = re.compile(
    r"(?<![a-z0-9])(bao cao|danh gia|ra soat|review|phan tich|lap ke hoach|de xuat|khuyen nghi|tu van)(?![a-z0-9])")


def needs_write(task_n: str) -> bool:
    """task_n đã norm(). Việc này có đòi tạo hoặc sửa file thật không?"""
    verb = _WRITE_VERB.search(task_n) is not None
    obj = _WRITE_OBJ.search(task_n) is not None or _FILE_EXT.search(task_n) is not None
    if not (verb and obj):
        return False
    # "đánh giá/rà soát ... " mà không nói rõ sửa/tạo file thì coi là báo cáo
    explicit = re.search(r"(?<![a-z0-9])(sua|tao file|viet code|implement|cap nhat file|refactor|fix|ghi file|ghi vao file)", task_n)
    if _READ_ONLY_HINT.search(task_n) and not explicit:
        return False
    return True


def score(key: str, primary: str, secondary: str = "") -> int:
    """Điểm chuyên môn: từ khóa trong việc được giao nặng 3, trong yêu cầu gốc nặng 1."""
    s = 0
    for kw in KEYWORDS.get(key, ()):
        if _has(primary, kw):
            s += 3
        elif secondary and _has(secondary, kw):
            s += 1
    return s


def best_for(task: str, request: str = "", prefer=None):
    """Trả (agent_key, điểm, cần_ghi_file, điểm_riêng_việc). prefer thắng khi hòa điểm."""
    task_n, req_n = norm(task), norm(request)
    write = needs_write(task_n)
    pool = [k for k in AGENTS if (can_write(k) if write else True)]
    scores = {k: score(k, task_n, req_n) for k in pool}
    prim = {k: score(k, task_n) for k in pool}      # chỉ tính từ khóa nằm trong chính việc được giao
    best = max(pool, key=lambda k: (scores[k], k == prefer, -_prio(k)))
    return best, scores[best], write, prim


# ------------------------------------------------------------------ định tuyến chính
def route_tasks(request: str, tasks: list) -> tuple:
    """tasks: [{"agent": <bất kỳ>, "task": "..."}]. Trả (tasks_đã_đúng, [câu mô tả thay đổi])."""
    changes, out = [], []
    for t in tasks:
        task = str(t.get("task", "")).strip()
        if not task:
            continue
        orig = resolve_agent(t.get("agent"))
        best, best_score, write, prim = best_for(task, request, prefer=orig)
        new, why = orig, ""

        if orig is None:
            new = best if (best_score > 0 or write) else DEFAULT_REPORT
            why = "agent không có trong danh sách"
        elif write and not can_write(orig):
            new = best
            why = f"{AGENTS[orig]['name']} chỉ được đọc và viết báo cáo, không có quyền sửa file"
        elif best != orig and prim[best] >= 3 and prim.get(orig, 0) == 0:
            new = best
            why = "agent được giao không có chuyên môn nào khớp với việc này"
        elif best != orig and prim[best] >= prim.get(orig, 0) + SWITCH_MARGIN:
            new = best
            why = "chuyên môn của người này khớp việc hơn"

        if new != orig:
            who = person(orig) if orig else f"'{t.get('agent')}'"
            changes.append(f"Chuyển việc từ {who} sang {person(new)}: {why}. Việc: {task[:80]}")
        out.append({"agent": new, "task": task})
    return out, changes


# ------------------------------------------------------------------ khách nói đích danh
def mentioned_agents(request: str) -> list:
    """Tìm các cụm 'giao cho Dũng', 'nhờ Bảo', 'bảo Quân review...'. Tên người phải viết hoa, tránh nhầm
    với từ thường như 'nam', 'long'."""
    found = []
    request = unicodedata.normalize("NFC", request)
    cue = r"(?i:giao việc cho|giao cho|nhờ|bảo|cho|để|yêu cầu)\s+(?i:anh |chị |bạn |em )?"
    for k, a in AGENTS.items():
        p = unicodedata.normalize("NFC", a.get("person", ""))
        pats = []
        if p:
            pats.append(cue + r"(?-i:" + re.escape(p) + r")(?!\w)")
        pats.append(cue + r"(?i:" + re.escape(unicodedata.normalize("NFC", a["name"])) + r")(?!\w)")
        if any(re.search(pt, request) for pt in pats):
            found.append(k)
    return found


def apply_mentions(request: str, tasks: list) -> tuple:
    """Nếu khách chỉ đích danh X mà X chưa có việc, đưa X vào việc khớp nhất (chỉ khi X làm được loại việc đó).
    Việc đã giao cho một người được nhắc tên thì không bị người nhắc sau đè lên, và không lấy việc duy nhất của ai."""
    changes = []
    req_n = norm(request)
    locked = {i for i, t in enumerate(tasks) if t["agent"] in mentioned_agents(request)}
    for key in mentioned_agents(request):
        if any(t["agent"] == key for t in tasks):
            continue
        candidates = []
        for i, t in enumerate(tasks):
            if i in locked:
                continue
            if sum(1 for x in tasks if x["agent"] == t["agent"]) < 2:
                continue
            if needs_write(norm(t["task"])) and not can_write(key):
                continue
            candidates.append((score(key, norm(t["task"]), req_n), -i, i))
        if not candidates:
            changes.append(f"Khách nhắc {person(key)} nhưng không có việc nào chuyển được mà không làm người khác mất việc, giữ nguyên kế hoạch")
            continue
        _, _, idx = max(candidates)
        old = tasks[idx]["agent"]
        tasks[idx] = {"agent": key, "task": tasks[idx]["task"]}
        locked.add(idx)
        changes.append(f"Theo yêu cầu của khách, giao việc '{tasks[idx]['task'][:60]}' cho {person(key)} (trước đó: {person(old)})")
    return tasks, changes


# ------------------------------------------------------------------ kế hoạch dự phòng
def fallback_plan(request: str) -> list:
    """Dùng khi Điều phối trả JSON hỏng: chọn 1 đến 2 người khớp nhất bằng từ khóa."""
    req_n = norm(request)
    write = needs_write(req_n)
    pool = [k for k in AGENTS if (can_write(k) if write else True)]
    ranked = sorted(pool, key=lambda k: (-score(k, req_n), _prio(k)))
    chosen = [k for k in ranked if score(k, req_n) > 0][:2] or [ranked[0] if write else DEFAULT_REPORT]
    return [{"agent": k, "task": request.strip()[:100]} for k in chosen]


def roster_table() -> str:
    """Bảng cho prompt của Điều phối: ai làm được gì và có quyền ghi file không."""
    label = {"dev": "SỬA FILE + chạy lệnh", "writer": "SỬA FILE (tài liệu)",
             "report": "CHỈ ĐỌC + báo cáo", "ops": "CHỈ ĐỌC + lệnh kiểm tra an toàn"}
    return "\n".join(f"- {k}: {person(k)}, {v['role']} [{label[KIND[k]]}]" for k, v in AGENTS.items())