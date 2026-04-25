# Phần mềm Tổng hợp Điểm Đội thi

Ứng dụng giúp tự động hóa quy trình làm sạch, khớp nối thông tin thí sinh và tính điểm trung bình cho các đội thi trong các cuộc thi có lượng thí sinh lớn.

## Hướng dẫn cài đặt

Để cài đặt môi trường cần thiết, vui lòng chạy lệnh sau trong terminal:

```bash
pip install -r requirements.txt
```

## Hướng dẫn sử dụng

Khởi chạy ứng dụng bằng Streamlit:

```bash
python -m streamlit run app.py
```

Sau khi ứng dụng khởi chạy, hãy tải lên đủ 4 file dữ liệu (Điểm/Thông tin của Học sinh và Sinh viên) tại thanh bên trái và bấm nút "Tính Điểm Đội Thi".

## Kiểm thử hệ thống

Bộ kiểm thử (Test Suite) bao gồm 22 kịch bản kiểm tra logic xử lý và giao diện. Để chạy kiểm thử:

```bash
python -m pytest -v
```
