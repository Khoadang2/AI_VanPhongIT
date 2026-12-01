# DESIGN.md — DESIGN CONSTITUTION
## Hiến pháp thiết kế giao diện & trải nghiệm người dùng

**Project:** PTP Smart Commune  
**Platform:** Flutter / Web / Mobile / 3D  
**Version:** 1.0  
**Priority:** MANDATORY — BẮT BUỘC TUÂN THỦ  
**Audience:** AI Agent / UI Designer / UX Designer / Frontend Developer / Mobile Developer / 3D Developer / QA

---

# 0. TUYÊN NGÔN THIẾT KẾ

Đây là tài liệu quy định tiêu chuẩn thiết kế chính thức của dự án.

Mọi AI Agent và Developer phải đọc toàn bộ tài liệu này trước khi:
- Thiết kế màn hình mới.
- Chỉnh sửa giao diện hiện có.
- Tạo component.
- Xây dựng dashboard.
- Thiết kế biểu đồ, bản đồ, sơ đồ thiết bị.
- Xây dựng văn phòng 3D.
- Tối ưu giao diện trên các kích thước màn hình.
- Refactor hoặc thay đổi hệ thống Design System.

## 0.1. Nguyên tắc tối cao

1. Không thiết kế theo sở thích cá nhân.
2. Không tự suy diễn yêu cầu khi chưa có căn cứ.
3. Không sao chép những mẫu UI đại trà từ Internet.
4. Không mặc định mọi ứng dụng đều phải có Sidebar, Header, Dashboard Card.
5. Không tái sử dụng bố cục cũ chỉ vì nó đã tồn tại.
6. Không thêm thành phần giao diện chỉ để lấp đầy khoảng trống.
7. Không hy sinh khả năng sử dụng để đổi lấy vẻ đẹp.
8. Không hy sinh tính nhất quán để tạo sự mới lạ.
9. Không thay đổi Design System nếu chưa được phê duyệt.
10. Không bàn giao giao diện khi chưa kiểm tra các trạng thái thực tế.

**Thiết kế phải xuất phát từ chức năng, dữ liệu, hành vi người dùng và bối cảnh vận hành. Không xuất phát từ xu hướng hoặc gu thẩm mỹ của Agent.**

## 0.2. Thứ tự ưu tiên khi có xung đột

Áp dụng thứ tự sau:

1. Yêu cầu nghiệp vụ đã được xác nhận.
2. An toàn vận hành và tính chính xác của dữ liệu.
3. Tài liệu DESIGN.md.
4. Design System và component dùng chung.
5. Kiến trúc kỹ thuật của dự án.
6. Quyết định UX/UI đã được phê duyệt.
7. Đề xuất cải tiến của Agent.

Nếu hai quy định mâu thuẫn, không được tự chọn phương án thuận tiện. Phải nêu rõ xung đột và xin quyết định.

---

# 1. QUY TRÌNH THIẾT KẾ BẮT BUỘC

Không được bắt đầu bằng việc viết giao diện ngay lập tức.

## Bước 1 — Đọc và phân tích

Trước khi thiết kế, Agent phải xác định:

- Màn hình phục vụ ai?
- Người dùng truy cập để làm gì?
- Hành động quan trọng nhất là gì?
- Dữ liệu nào cần được nhìn thấy ngay?
- Dữ liệu nào cần được ưu tiên?
- Hành động nào có rủi ro?
- Người dùng sử dụng thiết bị nào?
- Trạng thái nào có thể xảy ra?
- Có component hoặc màn hình tương tự trong dự án không?

## Bước 2 — Phân loại màn hình

Không được sử dụng một layout cho tất cả màn hình.

Phân loại theo mục đích:

| Loại màn hình | Mục đích |
|---|---|
| Monitoring | Theo dõi thông số, tình trạng |
| Control | Điều khiển thiết bị |
| Dashboard | Tổng quan và phát hiện bất thường |
| Management | Quản lý dữ liệu, người dùng |
| Configuration | Cấu hình hệ thống |
| Map | Hiển thị vị trí và phân bố |
| Automation | Thiết lập quy trình tự động |
| Notification | Theo dõi cảnh báo, sự kiện |
| Analytics | Phân tích và thống kê |
| 3D Environment | Không gian và điều phối trực quan |

Mỗi loại có cấu trúc phù hợp với nhiệm vụ. Không ép tất cả vào dạng thẻ.

## Bước 3 — Xác định thông tin phân cấp

Mỗi màn hình phải có:

- Primary Information: Thông tin quan trọng nhất.
- Secondary Information: Thông tin hỗ trợ.
- Tertiary Information: Thông tin chi tiết.
- Primary Action: Hành động chính.
- Secondary Action: Hành động phụ.

Không được để thông tin phụ có độ nổi bật lớn hơn thông tin chính.

## Bước 4 — Thiết kế

Chỉ bắt đầu triển khai sau khi xác định được cấu trúc thông tin và hành vi.

## Bước 5 — Kiểm tra

Kiểm tra thiết kế trên dữ liệu thực tế, nhiều trạng thái và nhiều kích thước màn hình.

## Bước 6 — Đối chiếu

Đối chiếu sản phẩm với DESIGN.md trước khi bàn giao.

---

# 2. DESIGN PRINCIPLES — NGUYÊN TẮC THIẾT KẾ

## 2.1. Functional First

Mọi thành phần giao diện phải có lý do tồn tại.

Không thêm:
- Card không có thông tin hữu ích.
- Icon không có chức năng.
- Nút không có hành động.
- Badge không mang ý nghĩa.
- Khoảng trống bị lấp bằng thành phần trang trí.
- Biểu đồ chỉ để giao diện trông chuyên nghiệp.

## 2.2. Information First

Người dùng phải hiểu tình trạng hệ thống trong thời gian ngắn nhất.

Ưu tiên:
- Số liệu quan trọng.
- Trạng thái hiện tại.
- Cảnh báo bất thường.
- Vị trí thiết bị.
- Hành động cần thực hiện.

Không bắt người dùng mở nhiều màn hình chỉ để tìm một thông số cơ bản.

## 2.3. Visual Hierarchy

Mỗi màn hình chỉ có một điểm nhấn chính.

Điểm nhấn có thể là:
- Một số liệu lớn.
- Một biểu đồ.
- Một sơ đồ.
- Một bản đồ.
- Một khu vực điều khiển.

Không sử dụng đồng thời quá nhiều điểm nhấn.

## 2.4. Consistency

Các thành phần có cùng chức năng phải có cùng cách thể hiện.

Ví dụ:
- Nút xác nhận có cùng quy chuẩn.
- Trạng thái thiết bị có cùng màu sắc.
- Số liệu có cùng kiểu chữ.
- Khoảng cách có cùng hệ thống.
- Component dùng chung không được tự tạo phiên bản khác.

## 2.5. Restraint

Ưu tiên sự tiết chế.

Không cần mọi khu vực đều có màu sắc, đường viền, icon, hiệu ứng và hình minh họa.

Giao diện tốt không phải giao diện có nhiều thành phần nhất.

## 2.6. Honest Interface

Giao diện phải phản ánh đúng trạng thái thực tế.

Không:
- Hiển thị thiết bị BẬT khi PLC chưa xác nhận.
- Hiển thị dữ liệu giả như dữ liệu thật.
- Giả lập thông số vận hành mà không có nhãn Demo.
- Hiển thị trạng thái thành công khi API chưa phản hồi.
- Che giấu trạng thái mất kết nối.

---

# 3. DESIGN SYSTEM — PTP SMART COMMUNE

## 3.1. Màu sắc

Nền tảng sử dụng Dark Theme làm giao diện chính thức.

| Vai trò | Mã màu | Quy định |
|---|---|---|
| Background | #0B0F17 | Nền toàn màn hình |
| Surface | #161D29 | Nền thẻ, vùng chức năng |
| Primary Text | #E6EAF2 | Nội dung chính |
| Secondary Text | #98A2B3 | Nội dung phụ |
| Success | #3DDC84 | Hoạt động bình thường |
| Warning | #F5B301 | Cảnh báo |
| Danger | #FF5A4F | Sự cố |
| Accent | #FF8A3D | Điểm nhấn và điều khiển BẬT |

Quy định:

- Chỉ sử dụng một màu Accent.
- Không gradient.
- Không sử dụng màu trang trí ngoài bảng màu.
- Không sử dụng màu trạng thái sai ngữ nghĩa.
- Không sử dụng màu xanh lá cho nút chính nếu nó không biểu thị trạng thái.
- Không dùng màu cam để trang trí mọi thành phần.

Màu Accent chỉ dành cho:
- Nút hành động chính.
- Thiết bị đang BẬT.
- Thành phần cần tương tác được ưu tiên.

Chữ trên nền Accent sử dụng #0B0F17.

Lưu ý: Phải kiểm tra lại tỷ lệ tương phản theo từng cặp màu thực tế, kích thước chữ và trạng thái tương tác trước khi xác nhận WCAG. Không mặc định mọi tổ hợp màu đều đạt chuẩn chỉ vì bảng màu đã được định nghĩa.

## 3.2. Typography

Font chính: **Be Vietnam Pro**.

Thang kích thước:

| Size | Công dụng |
|---|---|
| 12 | Metadata, chú thích |
| 14 | Nội dung phụ |
| 16 | Nội dung chính |
| 20 | Tiêu đề khu vực |
| 28 | Tiêu đề màn hình |
| 40 | Số liệu nổi bật |

Quy định:

- Không sử dụng quá nhiều font weight.
- Không dùng chữ viết hoa toàn bộ để trang trí.
- Không tùy tiện thay đổi kích thước chữ.
- Không dùng font display cho số liệu kỹ thuật.
- Tất cả số liệu đo lường phải dễ đọc.

Số liệu kW, V, A, °C, thời gian và đồng hồ sử dụng tabular figures:

`FontFeature.tabularFigures()`

## 3.3. Spacing

Chỉ sử dụng hệ thống bội số của 4:

`4 / 8 / 12 / 16 / 24 / 32`

Quy định:

- Padding màn hình: 16px.
- Column gap: 12px.
- Khoảng cách giữa các khu vực: 24px.
- Không sử dụng số đo tùy tiện.
- Không tạo khoảng cách khác biệt nếu không có lý do.

## 3.4. Grid

| Thiết bị | Grid |
|---|---|
| Mobile | 4 cột |
| Tablet | 8 cột |
| Desktop | Grid linh hoạt theo nội dung |

Không ép desktop layout thu nhỏ trực tiếp thành mobile.

Phải thiết kế lại cách sắp xếp thông tin theo không gian thực tế.

## 3.5. Border Radius

Chỉ sử dụng hai mức:

- 6px: Button, Input.
- 10px: Card.

Không sử dụng bo góc quá mức.

Không sử dụng card hình viên thuốc nếu không có yêu cầu chức năng.

## 3.6. Border và Shadow

- Không sử dụng shadow để tạo chiều sâu.
- Không sử dụng glow.
- Không sử dụng hiệu ứng phát sáng.
- Card dùng viền trắng có độ mờ 8%.
- Phân cấp bằng Surface, Border và Spacing.

## 3.7. Iconography

Icon phải có mục đích chức năng.

Quy định:
- Sử dụng một bộ icon nhất quán.
- Cùng chức năng phải dùng cùng biểu tượng.
- Không dùng emoji thay thế icon hệ thống.
- Không dùng icon để trang trí.
- Không trộn nhiều phong cách icon.
- Không tự vẽ icon khác biệt nếu đã có icon tương ứng.

---

# 4. COMPONENT GOVERNANCE

Các component dùng chung chính thức:

- AppCard
- StatusBadge
- RelayTile
- DiCell
- ConfirmActionDialog

## 4.1. Không được tự chế component trùng chức năng

Trước khi tạo component mới, Agent phải:

1. Kiểm tra thư viện component hiện tại.
2. Kiểm tra component có cùng chức năng không.
3. Kiểm tra khả năng mở rộng component hiện tại.
4. Chỉ tạo mới khi thực sự có nhu cầu khác biệt.

Không tạo AppCard2, NewCard, ModernCard chỉ vì muốn giao diện khác.

## 4.2. RelayTile

Trạng thái TẮT:
- Nền #161D29.
- Icon #98A2B3.
- Không sử dụng màu Accent.

Trạng thái BẬT:
- Viền #FF8A3D.
- Icon #FF8A3D.
- Hiển thị đúng trạng thái được xác nhận.

Trạng thái đang xử lý:
- Hiển thị loading.
- Khóa thao tác lặp không an toàn.
- Không tự chuyển trạng thái trước khi có xác nhận.

## 4.3. ConfirmActionDialog

Các thiết bị tải lớn như máy bơm, đèn đường và thiết bị có rủi ro vận hành phải xác nhận trước khi điều khiển.

Dialog phải có:
- Tên thiết bị.
- Hành động đang thực hiện.
- Trạng thái hiện tại.
- Hành động xác nhận.
- Hành động hủy.

Sau khi xác nhận:
- Hiển thị trạng thái đang xử lý.
- Chờ phản hồi thực tế từ PLC.
- Chỉ cập nhật trạng thái khi nhận được xác nhận.
- Nếu timeout hoặc lỗi, thông báo chính xác.
- Không giả lập kết quả thành công.

---

# 5. NAVIGATION ARCHITECTURE

Thanh điều hướng đáy gồm 4 mục:

1. Dashboard
2. Map
3. Automation
4. Notification

Nút Modules mở lưới 9 chức năng.

Quy định:
- Không tự ý thêm mục điều hướng.
- Không đổi thứ tự nếu chưa được duyệt.
- Không biến mọi chức năng thành tab chính.
- Không tạo nhiều cấp điều hướng không cần thiết.
- Không tạo menu chỉ để làm giao diện giống các mẫu Admin Dashboard.

---

# 6. SCREEN DESIGN RULES

## 6.1. Dashboard

Mục tiêu: Nhận biết tình trạng toàn hệ thống.

Phải ưu tiên:
- Tổng quan hoạt động.
- Thiết bị đang BẬT/TẮT.
- Cảnh báo.
- Thông số quan trọng.
- Những vấn đề cần xử lý.

Không:
- Nhồi quá nhiều card.
- Hiển thị số liệu không có giá trị vận hành.
- Dùng biểu đồ thay thế thông tin có thể đọc trực tiếp.
- Tạo nhiều KPI không có ý nghĩa.

## 6.2. Monitoring

Mục tiêu: Theo dõi dữ liệu.

Phải có:
- Giá trị hiện tại.
- Đơn vị đo.
- Thời điểm cập nhật.
- Trạng thái dữ liệu.
- Ngưỡng cảnh báo nếu có.

Không hiển thị dữ liệu cũ như dữ liệu thời gian thực.

## 6.3. Control

Mục tiêu: Điều khiển thiết bị an toàn.

Phải có:
- Tên thiết bị.
- Trạng thái thực tế.
- Nút điều khiển rõ ràng.
- Loading.
- Xác nhận nếu có rủi ro.
- Kết quả phản hồi từ PLC.

## 6.4. Map

Mục tiêu: Xác định vị trí và trạng thái phân bố thiết bị.

Ưu tiên bản đồ và thông tin vị trí.

Không:
- Đưa bản đồ vào card nhỏ không cần thiết.
- Chồng quá nhiều nhãn.
- Dùng màu không thống nhất với trạng thái hệ thống.

## 6.5. Automation

Mục tiêu: Quản lý quy trình tự động.

Phải thể hiện:
- Tên quy trình.
- Điều kiện kích hoạt.
- Hành động.
- Lịch chạy nếu có.
- Trạng thái.
- Lịch sử thực thi nếu có.

## 6.6. Notification

Mục tiêu: Giúp người dùng nhận biết và xử lý sự kiện.

Phân loại:
- Information.
- Warning.
- Critical.
- Resolved.

Không sử dụng badge chỉ để làm nổi bật số lượng không có ý nghĩa.

---

# 7. 3D DESIGN SYSTEM — VĂN PHÒNG 3D

Áp dụng riêng cho `index.html`.

## 7.1. Ngôn ngữ thiết kế

Phong cách:
- Industrial.
- Architectural.
- Minimal.
- Functional.
- Realistic spatial hierarchy.

Không thiết kế theo phong cách game, metaverse hoặc sci-fi nếu không được yêu cầu.

## 7.2. Vật liệu

- Gạch xám ấm.
- Bề mặt trung tính.
- Không lạm dụng vật liệu bóng.
- Không sử dụng texture quá nổi.
- Không tạo hiệu ứng phản chiếu không cần thiết.

## 7.3. Màu sắc

Bốn tông trung tính:
- Cát.
- Xám xanh.
- Thép.
- Đá.

Màu cam an toàn:

`#E8590C`

Chỉ dùng cho:
- Trung tâm điều phối.
- Thang máy.
- Đường kẻ hành lang khối dự án.

Màu trạng thái con người:
- Xám.
- Vàng.
- Xanh.
- Đỏ.

Phải giữ nguyên ý nghĩa trạng thái.

## 7.4. Quy tắc không gian

- Không đặt vật thể chỉ để lấp chỗ trống.
- Không tạo phòng không có chức năng.
- Không bố trí vật thể gây cản trở luồng di chuyển.
- Không làm sai tỷ lệ không gian.
- Không sử dụng ánh sáng quá mạnh.
- Không sử dụng animation gây mất tập trung.
- Không thay đổi cấu trúc kiến trúc đã được xác nhận nếu chưa được duyệt.

## 7.5. Hiệu năng

- Ưu tiên mô hình có số lượng polygon hợp lý.
- Tối ưu texture.
- Hạn chế ánh sáng động.
- Không tải tài nguyên không cần thiết.
- Kiểm tra hiệu năng khi có nhiều đối tượng.
- Không hy sinh hiệu năng chỉ để tăng hiệu ứng hình ảnh.

---

# 8. RESPONSIVE DESIGN

Bắt buộc kiểm tra:

| Viewport | Mục đích |
|---|---|
| 360px | Điện thoại nhỏ |
| 390px | Điện thoại phổ biến |
| 768px | Tablet |
| 1024px | Tablet ngang / màn hình nhỏ |
| 1440px | Desktop |

Quy định:

- Không xuất hiện horizontal overflow ngoài chủ đích.
- Không cắt nội dung quan trọng.
- Không làm nút quá nhỏ.
- Không để chữ đè lên icon.
- Không để các cột dữ liệu co lại đến mức khó đọc.
- Không ép desktop layout vào mobile.
- Không ẩn chức năng quan trọng chỉ vì thiếu không gian.

Touch target nên đạt tối thiểu 44 × 44 CSS px hoặc tiêu chuẩn nền tảng tương ứng.

---

# 9. ACCESSIBILITY & USABILITY

Mọi màn hình phải đáp ứng:

- Đọc được nội dung.
- Nhận biết được trạng thái.
- Điều khiển được bằng phương thức hỗ trợ phù hợp.
- Có nhãn cho nút và ô nhập.
- Có focus state.
- Có thông báo lỗi rõ ràng.
- Không chỉ sử dụng màu sắc để truyền đạt trạng thái.
- Không sử dụng chữ quá nhỏ cho thông tin quan trọng.

Mục tiêu tương phản:
- WCAG AA cho chữ thông thường.
- WCAG AA cho chữ lớn và thành phần giao diện theo tiêu chuẩn tương ứng.

Không tự tuyên bố đạt accessibility nếu chưa kiểm tra.

---

# 10. STATE MANAGEMENT — TRẠNG THÁI GIAO DIỆN

Mỗi màn hình phải thiết kế đủ các trạng thái:

| State | Cách thể hiện |
|---|---|
| Default | Trạng thái bình thường |
| Loading | Đang tải |
| Empty | Không có dữ liệu |
| Error | Có lỗi |
| Offline | Mất kết nối |
| Stale | Dữ liệu đã cũ |
| Disabled | Không thể thao tác |
| Success | Hoàn thành |
| Pending | Đang chờ xử lý |

Đặc biệt với hệ thống IoT:

- API lỗi không đồng nghĩa thiết bị TẮT.
- Mất kết nối không đồng nghĩa thiết bị TẮT.
- Chưa có phản hồi không đồng nghĩa hành động thất bại.
- Đang gửi lệnh không đồng nghĩa thiết bị đã thay đổi trạng thái.

Phải phân biệt rõ:
1. Command State.
2. Device State.
3. Connection State.
4. Data Freshness.

---

# 11. FORBIDDEN DESIGN PATTERNS — DANH SÁCH CẤM

Agent không được tự ý sử dụng những mẫu sau:

## 11.1. Màu sắc

- Gradient tím-xanh.
- Gradient nhiều màu.
- Glow.
- Neon.
- Shadow nhiều lớp.
- Glassmorphism trang trí.
- Màu sắc ngẫu nhiên.

## 11.2. Layout

- Lưới card bo tròn giống nhau toàn màn hình.
- Card lồng card không cần thiết.
- Sidebar mặc định cho mọi màn hình.
- Header quá cao.
- Dashboard KPI theo mẫu SaaS đại trà.
- Nhiều vùng thông tin cùng cấp độ ưu tiên.
- Khoảng trắng không có chủ đích.

## 11.3. Thành phần

- Icon trang trí.
- Emoji trang trí.
- Badge vô nghĩa.
- Nút không có hành động.
- Tooltip cho mọi thành phần.
- Animation chỉ để tạo hiệu ứng.
- Skeleton không phản ánh cấu trúc nội dung.

## 11.4. Nội dung

Cấm sử dụng các khẩu hiệu chung chung:

- Giải pháp toàn diện.
- Trải nghiệm vượt trội.
- Công nghệ hiện đại.
- Thân thiện với người dùng.
- Quản lý thông minh.
- Hệ thống tối ưu.

Chỉ sử dụng nội dung cụ thể, có dữ liệu hoặc có chức năng.

## 11.5. Thiết kế theo lối mòn

Không được mặc định:

- Dashboard phải có 4 KPI card.
- Mỗi chức năng phải là một card.
- Mỗi trang phải có biểu đồ.
- Mỗi trang phải có breadcrumb.
- Mỗi trang phải có sidebar.
- Mọi nút đều phải có icon.
- Mọi thông tin đều phải đặt trong khung.
- Mọi màn hình phải có cùng cấu trúc.

**Một layout chỉ được sử dụng khi phù hợp với mục tiêu và nội dung của màn hình. Không sử dụng vì đó là mẫu quen thuộc của Agent.**

---

# 12. ANTI-AI DESIGN — CHỐNG THIẾT KẾ RẬP KHUÔN CỦA AI

Đây là quy tắc bắt buộc dành riêng cho AI Agent.

## 12.1. Không tự động áp dụng mẫu thiết kế quen thuộc

AI không được lấy những mẫu đã học được từ các ứng dụng khác làm mặc định.

Không tự động:
- Chọn dashboard card.
- Chọn sidebar.
- Chọn gradient.
- Chọn bảng điều khiển kiểu SaaS.
- Chọn layout 3 cột.
- Chọn card statistics.
- Chọn icon minh họa.

Phải căn cứ vào nghiệp vụ thực tế của màn hình.

## 12.2. Không tự ý thêm chức năng

Không thêm:
- Nút.
- Bộ lọc.
- Tab.
- Menu.
- Thống kê.
- Biểu đồ.
- Thông báo.
- Thành phần điều khiển.

Nếu không có trong yêu cầu hoặc không có căn cứ nghiệp vụ, không được tự thêm.

Nếu thấy thực sự cần thiết, phải đề xuất riêng và chờ phê duyệt.

## 12.3. Không tự ý thay đổi thiết kế đã được duyệt

Khi chỉnh sửa một màn hình:
- Chỉ sửa phạm vi được yêu cầu.
- Không thay đổi toàn bộ layout.
- Không đổi màu hệ thống.
- Không đổi typography.
- Không thay đổi component dùng chung.
- Không ảnh hưởng những màn hình khác.

Nếu thay đổi một thành phần dùng chung làm ảnh hưởng toàn hệ thống, phải báo trước.

## 12.4. Không thiết kế chỉ dựa trên screenshot

Screenshot là nguồn tham khảo, không phải toàn bộ đặc tả.

Phải kiểm tra:
- Cấu trúc component.
- Dữ liệu thực tế.
- Hành vi.
- Trạng thái.
- Kích thước màn hình.
- Các ràng buộc kỹ thuật.

Không được bắt chước hình ảnh nhưng làm mất chức năng.

## 12.5. Không tự bịa dữ liệu

Mọi dữ liệu hiển thị phải thuộc một trong các loại:

- Dữ liệu thực.
- Dữ liệu mẫu có nhãn Demo.
- Dữ liệu giả lập được xác nhận.
- Placeholder có nhận diện rõ.

Không tạo số liệu giả nhưng hiển thị như dữ liệu thật.

## 12.6. Khi chưa đủ thông tin

Agent phải:
1. Liệt kê điều chưa rõ.
2. Phân biệt dữ kiện và giả định.
3. Nêu ảnh hưởng đến thiết kế.
4. Đề xuất phương án.
5. Chờ xác nhận nếu quyết định ảnh hưởng đáng kể đến nghiệp vụ hoặc Design System.

Không được âm thầm biến giả định thành yêu cầu chính thức.

---

# 13. CODE QUALITY & IMPLEMENTATION

Thiết kế và code phải nhất quán.

Quy định:

- Không hardcode màu sắc tùy tiện.
- Sử dụng Design Tokens.
- Không tạo component trùng chức năng.
- Không lặp lại logic UI.
- Không phá vỡ cấu trúc dự án.
- Không xóa chức năng hiện có khi refactor.
- Không sửa API hoặc logic PLC ngoài phạm vi yêu cầu.
- Không sử dụng dữ liệu giả trong môi trường production.
- Không để trạng thái giao diện tách rời trạng thái thực tế.

Flutter:
- Sử dụng ThemeData và hệ thống token chung.
- Tách component có khả năng tái sử dụng.
- Đảm bảo responsive.
- Kiểm soát typography và tabular figures.

Web:
- Sử dụng CSS variables hoặc token tương ứng.
- Tránh CSS override chồng chéo.
- Không tạo style trùng lặp.
- Kiểm soát responsive và accessibility.

3D:
- Quản lý vật liệu tập trung.
- Quản lý màu sắc theo token.
- Tối ưu asset.
- Không tạo hiệu ứng không cần thiết.

---

# 14. QA — KIỂM TRA TRƯỚC KHI BÀN GIAO

Không được bàn giao chỉ vì giao diện chạy được.

## 14.1. Viewport

- [ ] 360px.
- [ ] 390px.
- [ ] 768px.
- [ ] 1024px.
- [ ] 1440px.

## 14.2. Theme

- [ ] Dark Theme.
- [ ] Light Theme nếu sản phẩm hỗ trợ.
- [ ] Không sai màu token.
- [ ] Không có gradient ngoài quy định.

## 14.3. Component

- [ ] Đúng component dùng chung.
- [ ] Không có component trùng lặp.
- [ ] Đúng border radius.
- [ ] Đúng spacing.
- [ ] Đúng typography.

## 14.4. Data State

- [ ] Default.
- [ ] Loading.
- [ ] Empty.
- [ ] Error.
- [ ] Offline.
- [ ] Stale Data.
- [ ] Pending.
- [ ] Success.

## 14.5. Dữ liệu thực tế

- [ ] Tên thiết bị dài 40 ký tự.
- [ ] Giá trị số lớn.
- [ ] Giá trị âm nếu nghiệp vụ cho phép.
- [ ] Dữ liệu không có.
- [ ] Đơn vị đo dài.
- [ ] Thời gian cập nhật cũ.
- [ ] Dữ liệu bất thường.

## 14.6. Interaction

- [ ] Nút có hành động thực tế.
- [ ] Loading hoạt động.
- [ ] Không double-click gây lặp lệnh nguy hiểm.
- [ ] Dialog xác nhận hoạt động.
- [ ] Lỗi được hiển thị.
- [ ] Trạng thái thiết bị được xác nhận từ nguồn dữ liệu.
- [ ] Không giả lập thành công.

## 14.7. Visual Audit

- [ ] Không có bố cục đại trà không phù hợp.
- [ ] Không có thành phần trang trí vô nghĩa.
- [ ] Có một điểm nhấn chính.
- [ ] Thứ bậc thông tin rõ ràng.
- [ ] Không bị quá tải thị giác.
- [ ] Khoảng trắng có chủ đích.
- [ ] Đúng ngôn ngữ thiết kế dự án.

---

# 15. CHANGE MANAGEMENT — QUẢN LÝ THAY ĐỔI

DESIGN.md là nguồn quy định thiết kế chính thức.

Không được sửa trực tiếp các quy chuẩn đã khóa trong quá trình phát triển màn hình.

Nếu muốn thay đổi:

1. Xác định quy định cần thay đổi.
2. Nêu lý do.
3. Nêu vấn đề của quy định hiện tại.
4. Đề xuất quy định mới.
5. Đánh giá ảnh hưởng đến các màn hình và component.
6. Chờ người phụ trách phê duyệt.
7. Cập nhật DESIGN.md.
8. Sau đó mới triển khai thay đổi giao diện.

Mọi thay đổi phải có lý do và phạm vi rõ ràng.

---

# 16. DEFINITION OF DONE — ĐIỀU KIỆN HOÀN THÀNH

Một màn hình chỉ được xem là hoàn thành khi:

- Đúng yêu cầu nghiệp vụ.
- Đúng Design System.
- Không tự ý thêm chức năng.
- Không tự ý thay đổi màu sắc.
- Không sử dụng mẫu UI đại trà không phù hợp.
- Không có component trùng lặp.
- Đúng trạng thái dữ liệu.
- Responsive.
- Có thể sử dụng thực tế.
- Đã kiểm tra các trường hợp lỗi.
- Không phá vỡ chức năng hiện có.
- Đã thực hiện Visual Audit.

Nếu chưa đáp ứng, không được đánh dấu hoàn thành.

---

# 17. BẮT BUỘC BÁO CÁO SAU KHI THỰC HIỆN

Sau mỗi nhiệm vụ thiết kế hoặc chỉnh sửa giao diện, Agent phải báo cáo:

### 1. Phạm vi
Đã thực hiện những màn hình hoặc component nào?

### 2. Thiết kế
Đã sử dụng những quy tắc thiết kế nào?

### 3. Thay đổi
Những thành phần nào được thêm, sửa hoặc xóa?

### 4. Tuân thủ
Có điểm nào khác DESIGN.md không?

### 5. Kiểm thử
Đã kiểm tra viewport và trạng thái nào?

### 6. Vấn đề
Còn lỗi, giới hạn hoặc giả định nào chưa được xác nhận?

### 7. Kết quả
Đã hoàn thành đến mức nào? Có bằng chứng kiểm tra hay chưa?

Không được báo cáo đã kiểm tra nếu thực tế chưa kiểm tra.

---

# 18. FINAL DIRECTIVE — MỆNH LỆNH CUỐI CÙNG

Mọi AI Agent, Designer và Developer phải tuân thủ những nguyên tắc sau:

**DO NOT GUESS.**  
Không tự suy đoán yêu cầu.

**DO NOT INVENT.**  
Không tự tạo chức năng và dữ liệu.

**DO NOT OVERDESIGN.**  
Không thiết kế quá mức cần thiết.

**DO NOT COPY GENERIC UI.**  
Không sao chép giao diện đại trà.

**DO NOT BREAK CONSISTENCY.**  
Không phá vỡ tính nhất quán.

**DO NOT MODIFY LOCKED TOKENS.**  
Không tự ý thay đổi thông số đã khóa.

**DO NOT FAKE SYSTEM STATES.**  
Không giả lập trạng thái hệ thống.

**DO NOT CLAIM UNVERIFIED WORK.**  
Không tuyên bố đã kiểm tra nếu chưa có bằng chứng.

**DESIGN WITH PURPOSE.**  
Mỗi quyết định thiết kế phải có mục đích.

**DESIGN FOR THE REAL USER.**  
Thiết kế phục vụ người dùng và nghiệp vụ thực tế.

**FOLLOW THE DESIGN CONSTITUTION.**  
Tuân thủ hiến pháp thiết kế của dự án.

---

**END OF DESIGN CONSTITUTION**

Tài liệu này là tiêu chuẩn thiết kế bắt buộc của dự án. Mọi đề xuất thay đổi phải được phê duyệt và cập nhật vào tài liệu trước khi triển khai.