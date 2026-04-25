# PROJECT X-RAY DOCUMENTATION

Dự án: Phần mềm Tổng hợp Điểm Đội thi
Phiên bản: 1.0.0
Trạng thái: Hoàn thiện - Sẵn sàng bàn giao

## 1. Tổng quan (Overview)

Phần mềm được thiết kế để giải quyết bài toán thiếu nhất quán trong dữ liệu đăng ký và dữ liệu chấm điểm của các đội thi. Hệ thống tập trung vào 3 trụ cột chính:
- Làm sạch dữ liệu tự động (Clean): Xử lý các dòng rác, điền khuyết thông tin đội.
- Khớp nối thông minh (Smart Match): Sử dụng nhiều lớp định danh để tìm kiếm thí sinh trong file điểm (MSSV, Số điện thoại, Email, Họ Tên).
- Tính điểm chính quy (Score): Đảm bảo điểm trung bình đội được tính dựa trên sĩ số đăng ký thực tế, không chỉ dựa trên số người tham gia.

## 2. Kiến trúc hệ thống (Architecture)

### Cấu trúc thư mục
- `core/`: Chứa các module xử lý logic lõi.
  - `cleaner.py`: Module làm sạch file thông tin đầu vào.
  - `matcher.py`: Module khớp nối định danh thí sinh.
  - `scorer.py`: Module tổng hợp và tính toán điểm số.
  - `utils.py`: Chứa các hàm hỗ trợ tìm kiếm cột theo bí danh (Alias Mapping).
- `tests/`: Bộ test cases toàn diện cho hệ thống.
- `app.py`: Giao diện người dùng Streamlit.
- `requirements.txt`: Danh sách thư viện phụ thuộc.

### Luồng dữ liệu (Data Flow)
1. User Upload (app.py) -> Gửi file qua Streamlit buffer.
2. Cleaner Layer -> Bỏ skipped rows, forward-fill tên đội, xác định cột theo Alias.
3. Matcher Layer -> Thực hiện khớp tuần tự qua 4 tầng định danh, chuẩn hóa văn bản (bỏ dấu tiếng Việt, lowercase).
4. Scorer Layer -> Gộp dữ liệu 2 khối (Học sinh/Sinh viên), tính tổng điểm và chia cho tổng số thành viên đăng ký.
5. UI Layer -> Hiển thị bảng dữ liệu chi tiết (Transparency) và bảng kết quả cuối cùng.
6. Export Layer -> Chuyển đổi kết quả sang file Excel (.xlsx).

## 3. Đặc tả Logic cốt lõi (Core Logic Specs)

### Thuật toán Khớp nối thông minh (Smart Matching)
Hệ thống ưu tiên các key có độ chính xác từ cao đến thấp:
- Tầng 1: MSSV / Username (Khớp chính xác chuỗi).
- Tầng 2: Số điện thoại (Loại bỏ ký tự lạ, chuẩn hóa đầu số 0).
- Tầng 3: Email (Khớp chính xác chuỗi).
- Tầng 4: Họ Tên (Loại bỏ dấu tiếng Việt bằng unidecode, chuẩn hóa khoảng trắng và viết thường).

### Quy tắc tính điểm trung bình
Điểm của Đội = (Tổng điểm của các thành viên được tìm thấy) / (Tổng số thành viên có tên trong danh sách đăng ký gốc).
- Thí sinh không tìm thấy điểm sẽ được tính là 0 điểm.
- Nếu một thí sinh xuất hiện nhiều lần trong file điểm, hệ thống sẽ lấy điểm cao nhất của thí sinh đó.

## 4. Lịch sử thi công (Build History - TIP Traceability)

- TIP-001: Khởi tạo cấu trúc và xây dựng module Cleaner cơ bản.
- TIP-002: Triển khai thuật toán Matcher đa tầng và Scorer cơ bản.
- TIP-003: Xây dựng giao diện Streamlit ban đầu (Sidebar & Main Area).
- TIP-004: Tích hợp tính năng Excel Export và bộ Test Suite backend/UI.
- TIP-005-DEBUG: Nâng cấp cơ chế Alias Mapping (Bí danh cột) và sửa lỗi downcasting của Pandas.
- TIP-006-REFINE: Loại bỏ emoji toàn hệ thống, bổ sung bảng dữ liệu chi tiết cho tính minh bạch.
- TIP-007-XRAY: Đóng gói tài liệu bàn giao.
