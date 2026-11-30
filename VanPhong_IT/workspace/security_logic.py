import logging

# Module kiểm soát an ninh và phòng chống tấn công mạng
class SecurityControl:
    def __init__(self):
        self.logger = logging.getLogger("SecurityModule")
        
    def check_input_sanitization(self, data):
        """Kiểm tra và ngăn chặn các nguy cơ tiêm mã độc (XSS, SQL Injection)"""
        # Giả lập logic kiểm tra đầu vào
        if "<script>" in data or "SELECT *" in data.upper():
            self.logger.warning("Phát hiện nỗ lực tấn công tiềm ẩn!")
            return False
        return True

    def validate_access_control(self, user_role, resource):
        """Kiểm tra quyền truy cập của người dùng đối với tài nguyên"""
        allowed_roles = {"admin": ["config", "database"], "developer": ["code"]}
        if user_role not in allowed_roles or resource not in allowed_roles[user_role]:
            self.logger.error(f"Vi phạm quyền truy cập: {user_role} cố gắng truy cập {resource}")
            return False
        return True

    def log_security_event(self, event_type, details):
        """Ghi nhật ký sự kiện bảo mật"""
        self.logger.info(f"SECURITY EVENT [{event_type}]: {details}")
