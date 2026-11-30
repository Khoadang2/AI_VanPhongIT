# Cập nhật Giao diện Văn phòng IT 3D

## Các thay đổi đã thực hiện trong index.html:

1.  **CSS mới**: Thêm class `.sec-hd` để tạo tiêu đề nhóm công việc trong bảng chi tiết.
    ```css
    #dlgbody .sec-hd{font-size:12px;font-weight:bold;color:#64748b;padding:12px 0 4px;border-bottom:2px solid #1e293b;letter-spacing:1px}
    ```

2.  **Hàm `drawBoards`**: Cập nhật để ưu tiên hiển thị các công việc đang làm (`working`) và chờ (`pending`) lên đầu danh sách trên bảng treo tường 3D. Điều này giúp khách hàng dễ dàng thấy được "việc nào chưa làm xong" ngay lập tức mà không cần cuộn danh sách.

3.  **Hàm `renderDlg`**: Cấu trúc lại danh sách nhiệm vụ thành 2 nhóm rõ rệt:
    - **⏳ ĐANG THỰC HIỆN**: Các công việc đang xử lý hoặc đang chờ.
    - **✅ ĐÃ HOÀN TẤT**: Các công việc đã xong hoặc có lỗi.
    - Mỗi nhóm có đếm số lượng công việc đi kèm.

## Kết quả:
- Khách hàng có thể phân biệt ngay lập tức tiến độ công việc.
- Việc đang làm luôn nằm ở vị trí dễ quan sát nhất.
- Bảng chi tiết (Dialog) cung cấp cái nhìn phân loại chuyên nghiệp, không còn trộn lẫn các trạng thái.

---
**Ghi chú cho lập trình viên:** Đã cập nhật trực tiếp vào `index.html`.
