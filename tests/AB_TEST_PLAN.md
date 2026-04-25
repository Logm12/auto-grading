# Kế hoạch Thử nghiệm A/B (A/B Test Plan)

## 1. Giả thuyết (Hypothesis)
- **Vấn đề:** Việc upload 4 file ở thanh Side-bar có thể khiến người dùng cảm thấy "chật chội" và dễ nhầm lẫn thứ tự file do không gian hẹp.
- **Giả thuyết:** Nếu chuyển các khu vực upload file từ Sidebar ra vùng chính (Main Area) và sắp xếp theo dạng lưới (Grid), người dùng sẽ hoàn thành việc upload nhanh hơn và ít gặp lỗi "thiếu file".

## 2. Các biến thể (Variants)
- **Biến thể A (Control):** Giao diện hiện tại (Sidebar uploaders).
- **Biến thể B (Test):** Sử dụng `st.columns(2)` ở vùng chính để hiển thị 4 bộ upload file (Học sinh phía trên, Sinh viên phía dưới).

## 3. Chỉ số đo lường (Metrics)
- **Primary Metric:** Time-to-Action (TTA) - Thời gian từ lúc mở trang đến lúc bấm nút "Tính Điểm".
- **Guardrail Metric:** Tỷ lệ lỗi "Thiếu file" (Số lần bấm nút khi chưa đủ 4 file).

## 4. Thiết lập kỹ thuật (Implementation)
Sử dụng một tham số URL hoặc `st.query_params` để điều hướng biến thể:
```python
if st.query_params.get("version") == "B":
    # Render Main Area Grid
else:
    # Render Sidebar List (Default)
```

## 5. Thời gian và Mẫu (Sample Size)
- **MDE (Minimum Detectable Effect):** Giảm 15% thời gian TTA.
- **Thời gian dự kiến:** 2 tuần chấm điểm thi.
