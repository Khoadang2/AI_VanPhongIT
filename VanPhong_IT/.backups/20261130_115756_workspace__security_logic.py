import logging

# Module kiểm soát an ninh và phòng chống tấn công mạng
class SecurityGuard:
    def __init__(self):
        self.logger = logging.getLogger("SecurityModule")
        self.blocked_ips = []
        self.threat_signatures = ["SQL_INJECTION", "XSS_ATTACK", "BRUTE_FORCE"]

    def inspect_request(self, payload):
        """Kiểm tra các yêu cầu đến để phát hiện tấn công."""
        self.logger.info("Đang kiểm tra payload an ninh...")
        for threat in self.threat_signatures:
            if threat in payload.upper():
                self.logger.warning(f"Cảnh báo: Phát hiện tấn công {threat}!")
                return False
        return True

    def block_ip(self, ip_address):
        """Chặn IP khi phát hiện hành vi nghi vấn."""
        self.blocked_ips.append(ip_address)
        self.logger.info(f"IP {ip_address} đã bị đưa vào danh sách đen.")

def get_security_instance():
    return SecurityGuard()
