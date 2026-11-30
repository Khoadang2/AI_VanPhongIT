# Kế hoạch Giám sát, Sao lưu và Tối ưu Chi phí - SRE Sơn

## 1. Giám sát & Cảnh báo (Monitoring & Alerting)
- **Hệ thống métrics:** Sử dụng Prometheus & Grafana theo dõi CPU, RAM, Disk I/O, Network của máy chủ.
- **Health check:** Endpoint `/health` kiểm tra định kỳ mỗi 30 giây trạng thái của FastAPI (`server.py`) và kết nối cơ sở dữ liệu (`ledger.py`).
- **Cảnh báo (Alerting):** Tích hợp webhook gửi alert qua Telegram/Slack khi:
  - CPU usage > 85% trong 5 phút liên tiếp.
  - Disk usage > 90%.
  - Tỷ lệ lỗi API (5xx errors) > 2% trong 10 phút.

## 2. Kế hoạch Sao lưu (Backup Plan)
- **Sao lưu dữ liệu:** Tự động backup cơ sở dữ liệu và thư mục `workspace/` hàng ngày vào lúc 02:00 sáng.
- **Lưu trữ:** Lưu bản backup tại local và đồng bộ lên remote storage (S3 compatible) với chính sách giữ 7 bản backup gần nhất (retention policy 7 days).
- **Khôi phục (Disaster Recovery):** Định kỳ test khôi phục hàng tháng để đảm bảo tính toàn vẹn của dữ liệu.

## 3. Tối ưu Chi phí (Cost Optimization)
- **LLM Token Optimization:** Caching các prompt phổ biến, sử dụng model hiệu năng cao (Flash) cho các tác vụ nhẹ, chỉ dùng model lớn khi cần thiết (giảm 30-40% chi phí API).
- **Tài nguyên máy chủ:** Tự động scale down tài nguyên ngoài giờ hành chính hoặc sử dụng container với giới hạn resource chính xác.
