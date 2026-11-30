import streamlit as st
from agents import AGENTS
from events import RunLog
from orchestrator import run_office

st.set_page_config(page_title="Giám sát Văn phòng IT", page_icon="🏢", layout="wide")
st.title("🏢 Văn phòng IT AI: Bảng giám sát")

STATUS_LABEL = {"idle": "⚪ Rảnh", "working": "🟡 Đang làm", "done": "🟢 Xong", "error": "🔴 Lỗi"}
EVENT_ICON = {
    "start": "▶️", "planning": "🧭", "plan": "📋", "task_start": "🟡",
    "task_done": "🟢", "task_error": "🔴", "synthesizing": "🧭", "final": "🏁",
}

request = st.text_area("Giao việc cho văn phòng (bằng tiếng Việt hoặc Anh):", height=90,
                       placeholder="Ví dụ: Làm website quản lý đơn hàng cho cửa hàng nhỏ / Make a website to manage orders")
go = st.button("🚀 Bắt đầu", type="primary")

# Thêm logic dịch nếu cần (giả sử dùng llm.ask để dịch)
from llm import ask
def translate_request(text):
    prompt = f"Translate the following text to English, keeping context for a work task: {text}"
    return ask(prompt)


st.subheader("👥 Nhân sự")
board = st.empty()

col_a, col_b = st.columns([1, 1])
with col_a:
    st.subheader("🧭 Điều phối")
    director = st.empty()
    progress = st.progress(0.0)
    plan_box = st.empty()
with col_b:
    st.subheader("📜 Dòng thời gian")
    timeline = st.empty()

st.subheader("📂 Kết quả từng agent")
outputs = st.container()


def render_board(state, current):
    with board.container():
        keys = list(AGENTS.keys())
        for row in range(0, len(keys), 4):
            cols = st.columns(4)
            for col, k in zip(cols, keys[row:row + 4]):
                a = AGENTS[k]
                with col.container(border=True):
                    st.markdown(f"{a['emoji']} **{a['name']}**")
                    st.caption(STATUS_LABEL[state[k]])
                    if state[k] == "working" and current.get(k):
                        st.caption(f"→ {current[k][:80]}")


state = {k: "idle" for k in AGENTS}
current = {}
render_board(state, current)

if go and request.strip():
    log = RunLog()
    lines = []
    total = {"n": 1}
    done = {"n": 0}

    def on_event(type_, **data):
        ev = log.emit(type_, **data)
        agent = data.get("agent")
        name = AGENTS[agent]["name"] if agent in AGENTS else "Điều phối"
        lines.append(f"`{ev['time']}` {EVENT_ICON.get(type_, '•')} **{name}**: {data.get('msg', '')[:110]}")
        timeline.markdown("\n\n".join(lines[-14:]))

        if type_ in ("planning", "synthesizing"):
            director.info(data["msg"])
        elif type_ == "plan":
            total["n"] = max(len(data["tasks"]), 1)
            director.success(data["msg"])
            plan_box.markdown("\n".join(
                f"{i + 1}. {AGENTS[t['agent']]['emoji']} **{AGENTS[t['agent']]['name']}**: {t['task']}"
                for i, t in enumerate(data["tasks"])))
        elif type_ == "task_start":
            state[agent] = "working"
            current[agent] = data["task"]
            director.info(f"Đang giao việc {data['index'] + 1}/{total['n']} cho {name}")
            render_board(state, current)
        elif type_ in ("task_done", "task_error"):
            state[agent] = "done" if type_ == "task_done" else "error"
            done["n"] += 1
            progress.progress(done["n"] / (total["n"] + 1))
            render_board(state, current)
            with outputs:
                with st.expander(f"{AGENTS[agent]['emoji']} {name}: {current.get(agent, '')[:80]}"):
                    st.markdown(data.get("result") or f"Lỗi: {data.get('msg')}")
        elif type_ == "final":
            progress.progress(1.0)
            director.success("Hoàn thành")

    try:
        final = run_office(request, on_event)
        st.divider()
        st.subheader("📦 Báo cáo tổng hợp")
        st.markdown(final)
        st.caption(f"Log đã lưu: {log.path}")
    except Exception as e:
        director.error(f"Có lỗi: {e}")