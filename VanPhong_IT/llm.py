import os
import threading
import time

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

load_dotenv()

TIMEOUT_MS = int(float(os.getenv("OFFICE_LLM_TIMEOUT", "120")) * 1000)   # giây, mặc định 120
client = genai.Client(http_options=types.HttpOptions(timeout=TIMEOUT_MS))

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
        print("Không lấy được danh sách model:", e)
    names.sort(key=lambda n: "lite" in n)
    return names


MODELS = _available_models() or ["gemini-3.8-flash"]
print("Model sẽ thử theo thứ tự:", MODELS)

EMPTY_WITH_TOOLS = ("(Agent không trả lời bằng văn bản. Hãy xem bằng chứng công cụ thật bên dưới "
                    "để biết đã làm gì.)")


HARD_SECS = TIMEOUT_MS / 1000 + 15


def _generate(model, contents, cfg, deadline=None):
    """Có giới hạn thời gian (budget): gọi Gemini trong luồng riêng, chờ tối đa theo đồng hồ thật.
    Treo quá hạn thì bỏ luồng đó và báo lỗi, không kẹt mãi. Việc có công cụ (không budget) gọi thẳng như cũ."""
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
    print(f"[LLM] {model} lần {attempt + 1}: {type(e).__name__}: {str(e)[:150]}", flush=True)


def call_llm(system: str, prompt: str, json_mode: bool = False,
             tools=None, attachments=None, budget=None) -> str:
    """attachments: danh sách (bytes, mime_type) cho ảnh/PDF gửi kèm.

    - Có tools: công cụ có thể đã chạy (đã ghi file). Nếu model trả rỗng thì KHÔNG gọi lại
      (tránh làm việc hai lần), trả câu báo rỗng để orchestrator đối chiếu bằng chứng công cụ.
    - Không có tools: trả rỗng được coi là lỗi và thử lại/đổi model.
    """
    cfg = types.GenerateContentConfig(
        system_instruction=system,
        response_mime_type="application/json" if json_mode else None,
        tools=tools or None,
        automatic_function_calling=types.AutomaticFunctionCallingConfig(
            maximum_remote_calls=20
        ) if tools else None,
    )
    contents = [types.Part.from_bytes(data=b, mime_type=m) for b, m in (attachments or [])]
    contents.append(prompt)

    last_err = None
    deadline = time.time() + budget if budget else None   # budget: số giây tối đa chờ (dùng cho bước chia việc)
    for model in MODELS:
        for attempt in range(3):
            if deadline and time.time() > deadline:
                raise RuntimeError(f"Quá {budget:.0f}s chờ Gemini, lỗi cuối: {last_err}")
            try:
                r = _generate(model, contents, cfg, deadline)
                text = (r.text or "").strip()
                if text:
                    return text
                if tools:
                    return EMPTY_WITH_TOOLS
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
                break
            except Exception as e:                      # hết thời gian chờ, mất mạng...
                last_err = e
                _log(model, attempt, e)
                time.sleep(2 * (2 ** attempt))
    raise RuntimeError(f"Tất cả model đều lỗi: {last_err}")