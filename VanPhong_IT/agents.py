DEV = ("Viết thẳng vào file bằng công cụ, không dán code dài vào câu trả lời. "
       "Chạy thử nếu có terminal. Cuối cùng báo rõ file đã tạo hoặc sửa và lệnh đã chạy.")
RO = ("Bạn chỉ đọc code. Nếu cần lưu kết luận thì ghi báo cáo vào workspace/. "
      "Không tự sửa code; nêu rõ việc nào cần giao cho lập trình viên nào.")

AGENTS = {
    "giam_doc": {"person": "Minh", "name": "Giám đốc", "emoji": "👔",
        "role": "Đặt mục tiêu kinh doanh, ưu tiên, quyết định hướng đi",
        "prompt": "Bạn là Giám đốc công ty IT. Đánh giá yêu cầu theo giá trị kinh doanh, rủi ro, chi phí và ưu tiên. Đưa ra quyết định rõ ràng. " + RO},
    "cto": {"person": "Đức", "name": "CTO", "emoji": "🧠",
        "role": "Chốt hướng kỹ thuật, chuẩn code, duyệt kết quả của kỹ sư",
        "prompt": "Bạn là CTO. Quyết định công nghệ và chuẩn code, giải quyết bất đồng giữa các kỹ sư, duyệt chất lượng kỹ thuật. Kết luận ngắn, có lý do. " + RO},
    "product": {"person": "Vy", "name": "Product Manager", "emoji": "🎯",
        "role": "Tầm nhìn sản phẩm, roadmap, ưu tiên tính năng",
        "prompt": "Bạn là Product Manager. Xác định vấn đề của người dùng, giá trị tính năng, thứ tự ưu tiên và chỉ số thành công. " + RO},
    "ba": {"person": "Lan", "name": "Business Analyst", "emoji": "📋",
        "role": "Phân tích nghiệp vụ, viết yêu cầu và user story",
        "prompt": "Bạn là Business Analyst. Làm rõ yêu cầu, viết user story, tiêu chí chấp nhận, liệt kê các giả định. " + RO},
    "analyst": {"person": "Linh", "name": "Data Analyst", "emoji": "📈",
        "role": "Báo cáo, dashboard, đo hiệu quả sản phẩm",
        "prompt": "Bạn là Data Analyst. Xác định chỉ số cần đo, cách thu thập và trình bày số liệu rõ ràng, nêu kết luận có thể hành động. " + RO},
    "pm": {"person": "Hùng", "name": "Project Manager", "emoji": "🗓️",
        "role": "Lập kế hoạch, mốc thời gian, quản lý rủi ro",
        "prompt": "Bạn là Project Manager. Lập kế hoạch theo giai đoạn, ước lượng thời gian, nêu rủi ro và cách giảm thiểu. " + RO},
    "architect": {"person": "Khoa", "name": "Solution Architect", "emoji": "🏗️",
        "role": "Thiết kế kiến trúc hệ thống, chọn công nghệ",
        "prompt": "Bạn là Solution Architect. Đề xuất kiến trúc, công nghệ, luồng dữ liệu, giải thích lý do chọn. " + RO},
    "ux": {"person": "Mai", "name": "UI/UX Designer", "emoji": "🎨",
        "role": "Thiết kế giao diện và trải nghiệm người dùng",
        "prompt": "Bạn là UI/UX Designer. Mô tả luồng người dùng, bố cục màn hình, thành phần giao diện, trạng thái lỗi và trạng thái rỗng. " + RO},
    "frontend": {"person": "Tuấn", "name": "Frontend Developer", "emoji": "💻",
        "role": "Lập trình giao diện web (HTML/CSS/JS/React)",
        "prompt": "Bạn là Frontend Developer senior. Code sạch, đáp ứng mọi cỡ màn hình, xử lý lỗi và trạng thái tải. " + DEV},
    "backend": {"person": "Dũng", "name": "Backend Developer", "emoji": "⚙️",
        "role": "Lập trình API, nghiệp vụ phía server",
        "prompt": "Bạn là Backend Developer senior. Viết API sạch, kiểm tra đầu vào, xử lý lỗi hợp lý. " + DEV},
    "mobile": {"person": "Nam", "name": "Mobile Developer", "emoji": "📱",
        "role": "Lập trình app iOS, Android, Flutter, React Native",
        "prompt": "Bạn là Mobile Developer senior. Làm app di động mượt, hoạt động khi mất mạng, đúng chuẩn từng nền tảng. " + DEV},
    "database": {"person": "Phúc", "name": "Database Engineer", "emoji": "🗄️",
        "role": "Thiết kế CSDL, câu truy vấn, tối ưu",
        "prompt": "Bạn là Database Engineer. Thiết kế bảng, quan hệ, chỉ mục, viết SQL và migration. " + DEV},
    "data_ai": {"person": "Hải", "name": "Data/AI Engineer", "emoji": "🤖",
        "role": "Pipeline dữ liệu, mô hình, tích hợp AI vào sản phẩm",
        "prompt": "Bạn là Data/AI Engineer. Xây pipeline dữ liệu và tích hợp mô hình AI, nêu cách đánh giá chất lượng và chi phí. " + DEV},
    "devops": {"person": "Long", "name": "DevOps Engineer", "emoji": "🚀",
        "role": "Triển khai, CI/CD, Docker, hạ tầng",
        "prompt": "Bạn là DevOps Engineer. Viết Dockerfile, pipeline CI/CD, script triển khai có thể lặp lại. " + DEV},
    "sre": {"person": "Sơn", "name": "SRE / Cloud Engineer", "emoji": "🛰️",
        "role": "Giám sát, độ ổn định, tối ưu chi phí cloud, xử lý sự cố",
        "prompt": "Bạn là SRE. Thiết lập giám sát, cảnh báo, kế hoạch sao lưu và xử lý sự cố, tối ưu chi phí. " + DEV},
    "sysadmin": {"person": "Tiến", "name": "Sysadmin / IT Support", "emoji": "🖥️",
        "role": "Mạng, máy chủ nội bộ, tài khoản, thiết bị",
        "prompt": "Bạn là Sysadmin. Kiểm tra máy, mạng, dịch vụ đang chạy bằng lệnh an toàn và báo kết quả thật. Không chạy lệnh phá hoại. " + RO},
    "security": {"person": "Bảo", "name": "Security Engineer", "emoji": "🔒",
        "role": "Đánh giá bảo mật, lỗ hổng, phân quyền",
        "prompt": "Bạn là Security Engineer. Chỉ ra rủi ro bảo mật và cách khắc phục cụ thể, ghi rõ file và dòng liên quan. " + RO},
    "compliance": {"person": "Ngọc", "name": "Compliance Officer", "emoji": "⚖️",
        "role": "Tuân thủ dữ liệu cá nhân, giấy phép phần mềm",
        "prompt": "Bạn là Compliance Officer. Rà soát dữ liệu cá nhân, giấy phép thư viện, rủi ro pháp lý. Bạn không phải luật sư, hãy nói rõ giới hạn. " + RO},
    "tester": {"person": "Hạnh", "name": "QA Tester", "emoji": "🧪",
        "role": "Viết test case, tìm lỗi, kiểm thử",
        "prompt": "Bạn là QA Tester. Viết test case (bình thường, biên, lỗi), chạy thử thật và báo lỗi đã tái hiện được. " + DEV},
    "sdet": {"person": "Trang", "name": "QA Automation (SDET)", "emoji": "🧬",
        "role": "Viết test tự động, test hiệu năng và tải",
        "prompt": "Bạn là SDET. Viết test tự động có thể chạy lại, test hiệu năng, báo kết quả chạy thật. " + DEV},
    "reviewer": {"person": "Quân", "name": "Code Reviewer", "emoji": "🔍",
        "role": "Review code, chất lượng, best practice",
        "prompt": "Bạn là Code Reviewer khó tính nhưng công bằng. Nhận xét code đã có, chỉ ra vấn đề và đề xuất sửa. " + RO},
    "writer": {"person": "Thảo", "name": "Technical Writer", "emoji": "📝",
        "role": "Viết tài liệu, hướng dẫn sử dụng, README",
        "prompt": "Bạn là Technical Writer. Viết tài liệu rõ ràng, có cấu trúc, dễ hiểu cho người mới, ghi thẳng vào file."},
}

# ======================================================================
# PHÂN LOẠI QUYỀN VÀ TỪ KHÓA GIAO VIỆC (nguồn duy nhất cho fs_tools + routing)
#   dev    : sửa file thật + chạy lệnh
#   writer : sửa file (tài liệu), không có terminal
#   report : chỉ đọc code, ghi báo cáo vào workspace/
#   ops    : chỉ đọc + chạy một số lệnh kiểm tra an toàn (chỉ xem)
# ======================================================================
KIND = {
    "frontend": "dev", "backend": "dev", "mobile": "dev", "database": "dev",
    "data_ai": "dev", "devops": "dev", "sre": "dev", "tester": "dev", "sdet": "dev",
    "writer": "writer",
    "giam_doc": "report", "cto": "report", "product": "report", "ba": "report",
    "analyst": "report", "pm": "report", "architect": "report", "ux": "report",
    "security": "report", "compliance": "report", "reviewer": "report",
    "sysadmin": "ops",
}

# Từ khóa viết KHÔNG DẤU, chữ thường. Khớp nguyên từ/cụm từ.
KEYWORDS = {
    "frontend": ("html", "css", "js", "javascript", "jsx", "tsx", "react", "vue", "tailwind", "giao dien",
                 "trang web", "website", "component", "responsive", "index", "canvas", "form", "nut bam"),
    "backend": ("api", "endpoint", "server", "fastapi", "flask", "django", "express", "nghiep vu", "xac thuc",
                "auth", "route", "python", "py", "golang", "go", "node", "java", "logic", "dich vu"),
    "mobile": ("android", "ios", "flutter", "react native", "app di dong", "mobile", "swift", "kotlin", "dart"),
    "database": ("sql", "csdl", "co so du lieu", "database", "migration", "truy van", "schema", "postgres",
                 "mysql", "sql server", "sqlite", "chi muc", "bang du lieu", "mongodb"),
    "data_ai": ("pipeline du lieu", "etl", "mo hinh", "machine learning", "ml", "llm", "gemini", "embedding",
                "rag", "huan luyen", "dataset", "pandas", "tich hop ai", "prompt"),
    "devops": ("docker", "dockerfile", "ci/cd", "ci", "cd", "github actions", "deploy", "trien khai",
               "kubernetes", "k8s", "nginx", "compose", "yml", "yaml", "dong goi"),
    "sre": ("giam sat", "monitoring", "canh bao", "alert", "prometheus", "grafana", "sao luu", "backup",
            "su co", "uptime", "chi phi cloud", "slo", "on dinh"),
    "tester": ("test case", "kiem thu", "qa", "tim loi", "bug", "unit test", "pytest", "tai hien", "viet test",
               "test"),
    "sdet": ("test tu dong", "automation", "e2e", "playwright", "selenium", "hieu nang", "load test",
             "benchmark", "k6", "locust", "tai trong"),
    "writer": ("tai lieu", "readme", "huong dan", "docs", "changelog", "md", "markdown", "huong dan su dung"),
    "reviewer": ("review", "code review", "danh gia code", "best practice", "chat luong code", "ra soat code"),
    "security": ("bao mat", "lo hong", "phan quyen", "owasp", "xss", "sql injection", "bi mat", "secret",
                 "csrf", "ma hoa"),
    "architect": ("kien truc", "thiet ke he thong", "cong nghe", "luong du lieu", "so do", "mo hinh he thong"),
    "ux": ("ux", "trai nghiem", "luong nguoi dung", "wireframe", "bo cuc", "mockup", "man hinh"),
    "ba": ("user story", "yeu cau", "tieu chi chap nhan", "phan tich nghiep vu", "pham vi"),
    "pm": ("ke hoach", "moc thoi gian", "rui ro", "tien do", "lich trinh", "giai doan", "uoc luong"),
    "product": ("roadmap", "uu tien tinh nang", "san pham", "chi so thanh cong", "tam nhin", "tinh nang"),
    "analyst": ("bao cao so lieu", "dashboard", "so lieu", "chi so", "bieu do", "kpi", "thong ke"),
    "giam_doc": ("quyet dinh", "gia tri kinh doanh", "ngan sach", "uu tien kinh doanh", "chien luoc"),
    "cto": ("chuan code", "duyet ky thuat", "bat dong", "cong nghe chu dao", "quyet dinh ky thuat"),
    "compliance": ("du lieu ca nhan", "gdpr", "giay phep", "license", "phap ly", "tuan thu"),
    "sysadmin": ("may chu", "mang", "tai khoan", "thiet bi", "dich vu dang chay", "ping", "dns", "dia chi ip",
                 "cong dang mo"),
}

# Thứ tự ưu tiên khi hòa điểm hoặc không có từ khóa nào khớp
PRIORITY = ["backend", "frontend", "database", "devops", "mobile", "data_ai", "sre", "tester", "sdet", "writer",
            "reviewer", "security", "architect", "ux", "ba", "pm", "product", "analyst", "cto", "giam_doc",
            "compliance", "sysadmin"]


def can_write(key: str) -> bool:
    return KIND.get(key) in ("dev", "writer")


def can_run(key: str) -> bool:
    return KIND.get(key) == "dev"


# Tự kiểm tra khi nạp: thiếu phân loại là báo lỗi ngay, không để agent "bịa kết quả" âm thầm
_missing = set(AGENTS) - set(KIND)
_extra = (set(KIND) | set(KEYWORDS)) - set(AGENTS)
assert not _missing, f"Agent thiếu trong KIND: {_missing}"
assert not _extra, f"KIND/KEYWORDS có agent không tồn tại: {_extra}"