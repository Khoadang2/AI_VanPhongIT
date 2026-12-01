import logging
import os
import threading
import time
from paths import LOG_DIR

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

load_dotenv()


log = logging.getLogger("office")
if not log.handlers:
    log.setLevel(logging.INFO)
    _fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%H:%M:%S")
    _fh = logging.FileHandler(LOG_DIR / "office.log", encoding="utf-8")
    _fh.setFormatter(_fmt)
    _sh = logging.StreamHandler()
    _sh.setFormatter(_fmt)
    log.addHandler(_fh)
    log.addHandler(_sh)
    log.propagate = False

TIMEOUT_MS = int(float(os.getenv("OFFICE_LLM_TIMEOUT", "120")) * 1000)   # giây, mặc định 120
client = genai.Client(http_options=types.HttpOptions(timeout=TIMEOUT_MS))

# ---- Điều khiển chi phí (đều chỉnh được trong .env)
MAX_STEPS = int(os.getenv("OFFICE_MAX_STEPS", "20"))            # số lượt gọi công cụ tối đa cho một việc
TASK_TOKENS = int(os.getenv("OFFICE_TASK_TOKENS", "300000"))    # ngân sách token cho một việc (0 = không giới hạn)
KEEP_TURNS = int(os.getenv("OFFICE_KEEP_TOOL_TURNS", "3"))      # số lượt kết quả công cụ gần nhất giữ nguyên văn
PRUNE_KEEP = int(os.getenv("OFFICE_PRUNE_KEEP", "600"))         # kết quả công cụ cũ hơn bị cắt còn chừng này ký tự
TASK_SECS = float(os.getenv("OFFICE_TASK_SECS", "600"))            # tổng thời gian tối đa cho một việc có công cụ (0 = không giới hạn)
FALLBACK_MODEL = os.getenv("OFFICE_FALLBACK_MODEL", "gemini-2.5-flash")
THINK_DEFAULT = os.getenv("OFFICE_THINKING_BUDGET", "").strip()  # để trống = mặc định của model

SKIP = ("image", "tts", "live", "audio", "embedding", "robotics", "computer")


def _available_models():
    names = []
    try:
        for m in client.models.list():
            actions = getattr(m, "supported_actions", None) or []
            name = m.name.replace("models/", "")
            if "generateContent" in actions and "flash" in name \
               and not any(s in name for s in SKIP):
                names.append(name)
    except Exception as e:
        log.warning("Không lấy được danh sách model: %s", e)
    names.sort(key=lambda n: "lite" in n)
    return names


MODELS = _available_models() or [FALLBACK_MODEL]
CHEAP_FIRST = [m for m in MODELS if "lite" in m] + [m for m in MODELS if "lite" not in m]
log.info("Model sẽ thử theo thứ tự: %s", MODELS)

EMPTY_WITH_TOOLS = ("(Agent không trả lời bằng văn bản. Hãy xem bằng chứng công cụ thật bên dưới "
                    "để biết đã làm gì.)")
STEP_LIMIT = ("(Agent dùng hết {n} lượt công cụ mà chưa tổng kết. Hãy xem bằng chứng công cụ thật "
              "bên dưới để biết đã làm gì.)")
TIME_LIMIT = ("(Đã dừng vì việc này chạy quá {n}s (OFFICE_TASK_SECS). Hãy xem bằng chứng công cụ thật "
              "bên dưới để biết đã làm được gì.)")
TOKEN_LIMIT = ("(Đã dừng vì việc này vượt ngân sách {n} token (OFFICE_TASK_TOKENS). Hãy xem bằng chứng "
               "công cụ thật bên dưới để biết đã làm được gì.)")

HARD_SECS = TIMEOUT_MS / 1000 + 15


def _order(tier):
    """tier='cheap': thử model lite trước (dùng cho chia việc, tổng hợp, việc đơn giản)."""
    return CHEAP_FIRST if tier == "cheap" else MODELS


# ------------------------------------------------------------------ Đo token
_ulock = threading.Lock()
USAGE = {"calls": 0, "input": 0, "output": 0, "thinking": 0, "cached": 0}
USAGE_BY = {}                  # token theo từng agent (giao diện 3D hiển thị trên từng bàn)
_tl = threading.local()        # agent đang gọi, theo luồng


def _add_usage(r):
    u = getattr(r, "usage_metadata", None)
    ag = getattr(_tl, "agent", None) or "dieu_phoi"
    with _ulock:
        USAGE["calls"] += 1
        b = USAGE_BY.setdefault(ag, {"calls": 0, "input": 0, "output": 0, "thinking": 0})
        b["calls"] += 1
        if not u:
            return
        b["input"] += (getattr(u, "prompt_token_count", 0) or 0) + (getattr(u, "tool_use_prompt_token_count", 0) or 0)
        b["output"] += getattr(u, "candidates_token_count", 0) or 0
        b["thinking"] += getattr(u, "thoughts_token_count", 0) or 0
        USAGE["input"] += (getattr(u, "prompt_token_count", 0) or 0) + (getattr(u, "tool_use_prompt_token_count", 0) or 0)
        USAGE["output"] += getattr(u, "candidates_token_count", 0) or 0
        USAGE["thinking"] += getattr(u, "thoughts_token_count", 0) or 0
        USAGE["cached"] += getattr(u, "cached_content_token_count", 0) or 0


def usage_by() -> dict:
    with _ulock:
        return {k: {**v, "total": v["input"] + v["output"] + v["thinking"]} for k, v in USAGE_BY.items()}


def usage() -> dict:
    with _ulock:
        d = dict(USAGE)
    d["total"] = d["input"] + d["output"] + d["thinking"]
    return d


def usage_since(base: dict) -> dict:
    now = usage()
    d = {k: now[k] - base.get(k, 0) for k in now}
    d["total"] = d["input"] + d["output"] + d["thinking"]
    return d


def _k(n: int) -> str:
    return f"{n / 1000:.1f}k" if n >= 1000 else str(n)


def fmt_usage(d: dict) -> str:
    s = f"{_k(d['total'])} token (vào {_k(d['input'])}"
    if d["cached"]:
        s += f", trong đó cache {_k(d['cached'])}"
    s += f", ra {_k(d['output'])}"
    if d["thinking"]:
        s += f", nghĩ {_k(d['thinking'])}"
    return s + f"; {d['calls']} lượt gọi)"


# ------------------------------------------------------------------ Gọi Gemini
_think_bad = set()          # model đã từ chối cấu hình thinking


def _thinking_cfg(think, model=None):
    if think is None and THINK_DEFAULT:
        think = int(THINK_DEFAULT)
    if think is None or model in _think_bad:
        return None
    try:
        return types.ThinkingConfig(thinking_budget=int(think))
    except Exception:
        return None


def _config(system, json_mode, tools, think, model=None):
    kw = {"system_instruction": system,
          "response_mime_type": "application/json" if json_mode else None}
    if tools:
        kw["tools"] = tools
        # Tự chạy vòng lặp công cụ (xem _run_tools) để đo token và rút gọn lịch sử
        kw["automatic_function_calling"] = types.AutomaticFunctionCallingConfig(disable=True)
    tc = _thinking_cfg(think, model)
    if tc is not None:
        kw["thinking_config"] = tc
    return types.GenerateContentConfig(**kw)


def _generate(model, contents, cfg, deadline=None):
    """Có giới hạn thời gian (budget): gọi Gemini trong luồng riêng, chờ tối đa theo đồng hồ thật.
    Treo quá hạn thì bỏ luồng đó và báo lỗi, không kẹt mãi."""
    if not deadline:
        return client.models.generate_content(model=model, contents=contents, config=cfg)
    limit = max(5.0, min(HARD_SECS, deadline - time.time()))
    box = {}

    def run():
        try:
            box["r"] = client.models.generate_content(model=model, contents=contents, config=cfg)
        except BaseException as e:
            box["e"] = e

    th = threading.Thread(target=run, daemon=True)
    th.start()
    th.join(limit)
    if th.is_alive():
        raise TimeoutError(f"{model} không phản hồi sau {limit:.0f}s")
    if "e" in box:
        raise box["e"]
    return box["r"]


def _log(model, attempt, e):
    log.warning("[LLM] %s lần %d: %s: %s", model, attempt + 1, type(e).__name__, str(e)[:150])


def _request(order, contents, system, json_mode, tools, think, deadline, allow_empty, budget=None):
    """Một lượt gọi, có thử lại và đổi model. Trả (response, model đã chạy được)."""
    last_err = None
    for model in order:
        for attempt in range(3):
            if deadline and time.time() > deadline:
                raise RuntimeError(f"Quá thời gian chờ Gemini ({budget or 0:.0f}s), lỗi cuối: {last_err}")
            cfg = _config(system, json_mode, tools, think, model)
            uses_think = getattr(cfg, "thinking_config", None) is not None
            try:
                r = _generate(model, contents, cfg, deadline)
                _add_usage(r)
                if allow_empty or (r.text or "").strip() or r.function_calls:
                    return r, model
                last_err = RuntimeError(f"{model} trả về rỗng (có thể bị chặn an toàn)")
                break                                  # thử model kế tiếp
            except errors.ServerError as e:
                last_err = e
                _log(model, attempt, e)
                time.sleep(2 * (2 ** attempt))
            except errors.ClientError as e:
                last_err = e
                _log(model, attempt, e)
                if e.code == 429:
                    time.sleep(15)
                    continue
                if e.code == 400 and uses_think and "think" in str(e).lower():
                    _think_bad.add(model)              # chỉ tắt thinking cho model này, model khác vẫn dùng
                    log.warning("[LLM] %s từ chối thinking_config, tắt cho model này", model)
                    continue
                break
            except Exception as e:                      # hết thời gian chờ, mất mạng...
                last_err = e
                _log(model, attempt, e)
                time.sleep(2 * (2 ** attempt))
    raise RuntimeError(f"Tất cả model đều lỗi: {last_err}")


# ------------------------------------------------------------------ Vòng lặp công cụ
def _prune(contents):
    """Kết quả công cụ cũ (đặc biệt read_file) bị gửi lại ở MỌI lượt sau. Giữ nguyên văn KEEP_TURNS lượt gần nhất,
    các lượt cũ hơn cắt còn PRUNE_KEEP ký tự. Đây là chỗ tiết kiệm token lớn nhất khi agent đọc nhiều file."""
    idx = [i for i, c in enumerate(contents)
           if c.role == "user" and c.parts and any(getattr(p, "function_response", None) for p in c.parts)]
    for i in idx[:-KEEP_TURNS] if KEEP_TURNS > 0 else idx:
        for p in contents[i].parts:
            fr = getattr(p, "function_response", None)
            if not fr or not isinstance(fr.response, dict):
                continue
            v = str(fr.response.get("result", ""))
            if len(v) > PRUNE_KEEP:
                fr.response = {"result": v[:PRUNE_KEEP] + f"\n…[đã rút gọn {len(v) - PRUNE_KEEP} ký tự "
                               "kết quả cũ; gọi lại công cụ nếu cần]"}


def _run_tools(system, contents, tools, think, order):
    tool_map = {fn.__name__: fn for fn in tools}
    base = usage()
    deadline = time.time() + TASK_SECS if TASK_SECS else None
    for step in range(MAX_STEPS):
        if deadline and time.time() > deadline:
            log.warning("[LLM] vượt %.0fs cho một việc, dừng sau %d lượt", TASK_SECS, step)
            return TIME_LIMIT.format(n=int(TASK_SECS))
        try:
            r, model = _request(order, contents, system, False, tools, think, deadline, allow_empty=True, budget=TASK_SECS)
        except RuntimeError:
            if deadline and time.time() > deadline:
                return TIME_LIMIT.format(n=int(TASK_SECS))
            raise
        order = [model] + [m for m in order if m != model]      # lượt sau dùng luôn model đã chạy được
        calls = r.function_calls or []
        if not calls:
            return (r.text or "").strip() or EMPTY_WITH_TOOLS
        contents.append(r.candidates[0].content)               # giữ nguyên (kể cả thought signature)
        parts = []
        for fc in calls:
            fn = tool_map.get(fc.name)
            if fn is None:
                out = f"LỖI: không có công cụ {fc.name}"
            else:
                try:
                    out = fn(**(fc.args or {}))
                except Exception as e:
                    out = f"LỖI: {e}"
            parts.append(types.Part.from_function_response(name=fc.name, response={"result": str(out)}))
        contents.append(types.Content(role="user", parts=parts))
        _prune(contents)
        if TASK_TOKENS and usage_since(base)["total"] >= TASK_TOKENS:
            log.warning("[LLM] vượt ngân sách %d token cho một việc, dừng sau %d lượt", TASK_TOKENS, step + 1)
            return TOKEN_LIMIT.format(n=TASK_TOKENS)
    return STEP_LIMIT.format(n=MAX_STEPS)


def call_llm(system: str, prompt: str, json_mode: bool = False,
             tools=None, attachments=None, budget=None, think=None, tier=None, agent=None) -> str:
    """attachments: danh sách (bytes, mime_type) cho ảnh/PDF gửi kèm.
    think: số token "nghĩ" tối đa (0 = tắt). None = mặc định của model hoặc OFFICE_THINKING_BUDGET.
    tier: 'cheap' = thử model lite trước.

    - Có tools: chạy vòng lặp công cụ tại đây. Nếu model trả rỗng thì KHÔNG gọi lại (tránh làm việc hai lần),
      trả câu báo rỗng để orchestrator đối chiếu bằng chứng công cụ.
    - Không có tools: trả rỗng được coi là lỗi và thử lại/đổi model.
    """
    _tl.agent = agent
    parts = [types.Part.from_bytes(data=b, mime_type=m) for b, m in (attachments or [])]
    parts.append(types.Part.from_text(text=prompt))
    contents = [types.Content(role="user", parts=parts)]
    order = _order(tier)
    if tools:
        return _run_tools(system, contents, tools, think, order)
    deadline = time.time() + budget if budget else None   # budget: số giây tối đa chờ (dùng cho bước chia việc)
    r, _ = _request(order, contents, system, json_mode, None, think, deadline, allow_empty=False, budget=budget)
    return (r.text or "").strip()