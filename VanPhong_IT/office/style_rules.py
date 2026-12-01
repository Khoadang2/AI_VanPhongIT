"""Quy tắc viết cho mọi agent (rút từ Wikipedia 'Signs of AI writing') và bộ quét vi phạm.

style_for(key) -> đoạn đưa vào system prompt.  SYNTH -> phần thêm cho bước tổng hợp.
lint(text)     -> danh sách vi phạm, KHÔNG tốn token. Orchestrator gắn kết quả vào 'Đối chiếu thật'.
Quy tắc nhằm viết rõ và đúng, không nhằm qua mặt công cụ phát hiện AI.
"""
import re

RULES = (
    "QUY TẮC VIẾT (bắt buộc): "
    "1) Câu đầu đoạn là ý chính; dùng 'là', 'có' thay cho 'đóng vai trò là', 'sở hữu'. "
    "2) Không tính từ tâng bốc (toàn diện, mạnh mẽ, hiện đại, liền mạch) nếu không kèm số liệu hoặc hành vi đo được. "
    "3) Cấm 'đóng vai trò then chốt', 'là minh chứng cho', 'bước ngoặt'. "
    "4) Cấm mệnh đề đuôi kiểu ', làm nổi bật/phản ánh/nhấn mạnh tầm quan trọng của...'. "
    "5) Cấm 'không chỉ... mà còn', 'không phải... mà là'. "
    "6) Số ý bằng số ý thật, đừng ép ba ý. "
    "7) Không 'theo các chuyên gia' mà không nêu tên nguồn; chưa có nguồn thì ghi 'chưa có nguồn'. "
    "8) Cấm 'điều quan trọng cần lưu ý', 'không thể phủ nhận', 'tóm lại', 'nhìn chung', 'hy vọng hữu ích'. "
    "9) Không lời chào, xin lỗi, tự nhận là AI, không hỏi lại ở cuối. "
    "10) Không emoji trang trí, không gạch dài (—) thay dấu phẩy, tiêu đề chỉ viết hoa chữ đầu câu, in đậm tối thiểu. "
    "11) Không bịa số liệu, API, thư viện, link; điều chưa kiểm chứng ghi 'chưa xác minh'."
)
SYNTH = " Tóm tắt thuần văn bản, không Markdown đậm, không emoji, không câu chốt. " + RULES

_KIND_NOTE = {
    "dev": " Code và commit message cũng theo quy tắc: tên biến rõ nghĩa, comment nói LÝ DO chứ không lặp lại code.",
    "writer": " Tài liệu kỹ thuật: ví dụ chạy được, lệnh thật, không mô tả suông.",
}


def style_for(agent_key: str) -> str:
    try:
        from agents import KIND
        return RULES + _KIND_NOTE.get(KIND.get(agent_key), "")
    except Exception:
        return RULES


# ----------------------------------------------------------------- bộ quét
def _p(rx, why, sev="warn"):
    return (re.compile(rx, re.I | re.U), why, sev)


PATTERNS = [
    # dấu vết kỹ thuật: gần như chắc chắn là lỗi
    _p(r"contentReference|oaicite|oai_citation|turn\d+(?:search|news|file)\d+|attributableIndex|\[cite:\s*[\d, ]+\]",
       "mã trích dẫn nội bộ của chatbot", "error"),
    _p(r"(?:là một |theo )?(?:mô hình|trợ lý) (?:ngôn ngữ|AI)|as an ai\b|language model|đến thời điểm huấn luyện|knowledge cutoff",
       "câu tự nhận là AI hoặc nhắc dữ liệu huấn luyện", "error"),
    # ngôn ngữ
    _p(r"đóng vai trò (?:then chốt|quan trọng|cốt lõi|trung tâm|là)|pivotal|crucial role|plays? a (?:vital|key|significant) role",
       "thổi phồng tầm quan trọng / né 'là'"),
    _p(r"là (?:minh chứng|bằng chứng sống động)|bước ngoặt|di sản lâu dài|stands? as a testament|enduring legacy|rich (?:cultural )?heritage",
       "cụm sáo rỗng về ý nghĩa"),
    _p(r",\s*(?:làm nổi bật|nhấn mạnh|phản ánh|cho thấy|thể hiện|khẳng định)\s+(?:tầm quan trọng|sự quan trọng|vai trò|sự liên quan)",
       "mệnh đề đuôi mơ hồ"),
    _p(r"không chỉ\b.{3,80}?\bmà còn|không phải\b.{3,60}?\bmà là|not only\b.{3,80}?\bbut also|it'?s not\b.{3,50}?\bit'?s",
       "khuôn đối lập"),
    _p(r"điều quan trọng (?:cần|là)\s*(?:lưu ý|nhớ)|cần (?:lưu ý|nhấn mạnh) rằng|không thể phủ nhận|it is (?:important|worth) (?:to note|noting)|no discussion would be complete",
       "bình luận biên tập"),
    _p(r"(?:^|\n|[.!?]\s)\s*(?:tóm lại|nhìn chung|tổng kết lại|in (?:conclusion|summary)|overall)\b",
       "câu chốt đoạn"),
    _p(r"hy vọng (?:(?:thông tin|điều|bài viết|câu trả lời) )?(?:này )?(?:hữu ích|giúp ích)|hope this helps|bạn có muốn mình|let me know if",
       "câu xã giao của chatbot"),
    _p(r"(?:^|[.!?]\s+)(?:hơn nữa|bên cạnh đó|ngoài ra|furthermore|moreover|additionally)\b,?",
       "chuyển ý máy móc (kiểm tra có quan hệ thật không)"),
    _p(r"(?:các |nhiều )?(?:chuyên gia|nhà nghiên cứu|nguồn tin|người dùng) (?:cho rằng|tin rằng|nhận định)|experts (?:say|believe)|studies show",
       "quy kết mơ hồ, thiếu nguồn"),
    _p(r"\b(?:toàn diện|mạnh mẽ|liền mạch|đột phá|tối ưu hóa trải nghiệm|nâng tầm|robust|seamless|comprehensive|transformative|cutting-edge|vibrant|tapestry|delve)\b",
       "tính từ quảng cáo / từ vựng 'AI'"),
    _p(r"trong bối cảnh (?:hiện nay|công nghệ|chuyển đổi số)|in today'?s (?:fast-paced |digital )?world",
       "mở bài sáo rỗng"),
    # phong cách
    _p(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", "emoji", "info"),
    _p(r"—", "gạch dài", "info"),
    _p(r"^#{1,6}\s+(?:[A-Z][a-z]+\s+){2,}[A-Z][a-z]+\s*$", "tiêu đề Title Case", "info"),
    _p(r"(?:^|\n)\s*[-*]\s+\*\*[^*\n]{2,40}:?\*\*:?\s", "danh sách mục mở bằng tiêu đề đậm", "info"),
]
_SEV = {"error": 0, "warn": 1, "info": 2}
_CODE = re.compile(r"```.*?```", re.S)


def lint(text: str, include_info: bool = False, limit: int = 12) -> list:
    """Trả [{'sev','why','snippet'}], lỗi nặng trước. Bỏ qua khối code."""
    body = _CODE.sub(" ", text or "")
    out = []
    for rx, why, sev in PATTERNS:
        if sev == "info" and not include_info:
            continue
        m = rx.search(body)
        if m:
            s = max(m.start() - 20, 0)
            out.append({"sev": sev, "why": why, "snippet": body[s:m.end() + 20].replace("\n", " ").strip()[:90]})
    out.sort(key=lambda d: _SEV[d["sev"]])
    return out[:limit]


def lint_summary(text: str) -> str:
    hits = lint(text)
    if not hits:
        return ""
    return "Lỗi văn phong: " + "; ".join(f"{h['why']} (“{h['snippet']}”)" for h in hits[:4])