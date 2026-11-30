### Báo cáo kiến trúc đề xuất: Tự động hóa và song song hóa công việc

#### 1. Đề xuất kiến trúc
Để thực hiện việc giao nhiều công việc song song (multi-tasking) và tự động hóa:
- **Async Orchestration**: Chuyển đổi `run_office` sang cơ chế bất đồng bộ (`asyncio`). Thay vì chờ đợi tuần tự từng task, hệ thống sẽ đẩy các tác vụ vào một `asyncio.TaskGroup` hoặc danh sách `asyncio.gather`.
- **Worker Pool**: Các Agent sẽ được kích hoạt như các coroutine riêng biệt, cho phép thực thi đồng thời.
- **Dependency Management**: Nếu có các task phụ thuộc, dùng cấu trúc đồ thị (DAG) để đảm bảo các nhánh công việc không phụ thuộc nhau có thể chạy cùng lúc.

#### 2. Các thay đổi dự kiến
- Sửa `orchestrator.py`: Thay vòng lặp `for` tuần tự bằng logic `asyncio`.
- Cập nhật `app.py`: Đảm bảo giao diện/API hỗ trợ đẩy danh sách task và nhận thông báo cập nhật trạng thái bất đồng bộ (qua WebSocket hoặc tương đương).

#### 3. Kế hoạch triển khai
- Ưu tiên 1: Chuyển logic `run_task` thành hàm `async`.
- Ưu tiên 2: Điều chỉnh hàm `run_office` để khởi chạy đồng thời tối đa N agent (với N là số lượng agent hợp lệ trong plan).
- Ưu tiên 3: Cập nhật giao diện để hiển thị trạng thái của nhiều luồng cùng lúc.
