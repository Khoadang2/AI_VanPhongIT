import os
import time
from datetime import datetime
from dotenv import load_dotenv
from google import genai
from google.genai import types, errors

load_dotenv()
client = genai.Client()

# ---------- Các công cụ (tools) ----------
def get_current_time() -> str:
    """Trả về ngày giờ hiện tại của máy."""
    return datetime.now().strftime("%d/%m/%Y %H:%M:%S")

def calculate(expression: str) -> str:
    """Tính một biểu thức toán học đơn giản, ví dụ '12 * (3 + 4)'."""
    allowed = set("0123456789+-*/(). ")
    if not set(expression) <= allowed:
        return "Biểu thức không hợp lệ."
    try:
        return str(eval(expression))
    except Exception as e:
        return f"Lỗi: {e}"

def read_text_file(filename: str) -> str:
    """Đọc nội dung một file .txt nằm trong thư mục 'data'."""
    safe_name = os.path.basename(filename)
    path = os.path.join("data", safe_name)
    if not os.path.exists(path):
        return "Không tìm thấy file."
    with open(path, encoding="utf-8") as f:
        return f.read()

# ---------- Cấu hình agent ----------
config = types.GenerateContentConfig(
    system_instruction=(
        "Bạn là trợ lý hữu ích, trả lời bằng tiếng Việt. "
        "Hãy dùng công cụ khi cần thông tin chính xác."
    ),
    tools=[get_current_time, calculate, read_text_file],
)

# ---------- Tự lấy danh sách model dùng được ----------
SKIP = ("image", "tts", "live", "audio", "embedding", "robotics", "computer")

def available_models():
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
    names.sort(key=lambda n: "lite" in n)  # bản lite xếp sau
    return names

MODELS = available_models() or ["gemini-3.8-flash"]
print("Model sẽ thử theo thứ tự:", MODELS)

history = []

def ask(user_input: str) -> str:
    global history
    for model in MODELS:
        for attempt in range(2):
            try:
                chat = client.chats.create(model=model, config=config, history=history)
                response = chat.send_message(user_input)
                history = chat.get_history()
                return f"({model}) {response.text}"
            except errors.ServerError:
                wait = 2 * (2 ** attempt)
                print(f"[{model} đang bận, thử lại sau {wait}s...]")
                time.sleep(wait)
            except errors.ClientError as e:
                print(f"[Lỗi với {model}: mã {e.code}. Thử model khác...]")
                break
    return "Xin lỗi, tất cả model đang quá tải hoặc không dùng được. Thử lại sau ít phút nhé."

print("Agent sẵn sàng. Gõ 'thoat' để thoát.")
while True:
    user_input = input("\nBạn: ")
    if user_input.strip().lower() in ("thoat", "exit"):
        break
    print("Agent:", ask(user_input))