import pandas as pd

# Global configuration to handle FutureWarnings and behavior
try:
    pd.set_option('future.no_silent_downcasting', True)
except Exception:
    # Handle cases where the pandas version is older and doesn't support this option
    pass

# Aliases Registry
COLUMN_ALIASES = {
    'Điểm': ["Điểm", "Diem", "Score", "Tổng điểm", "Points", "Final Score"],
    'Họ Tên': ["Họ và Tên", "Họ Tên", "HoTen", "Thành viên", "Ten", "Name", "Full Name"],
    'MSSV': ["MSSV", "MS SV", "Mã SV", "Username", "MaSinhVien", "Student ID", "ID"],
    'Đội thi': ["Đội thi", "Doi thi", "Tên Đội", "Team", "Group", "Nhóm"],
    'Số điện thoại': ["Số điện thoại", "So dien thoai", "SĐT", "SĐT", "Phone", "Mobile"],
    'Email': ["Email", "Địa chỉ Email", "Mail"]
}

NUMERIC_ALIASES = {
    'Điểm': ["Điểm", "Diem", "Score", "Tổng điểm", "Points"],
    'Số câu đúng': ["Số câu đúng", "SoCauDung", "Correct", "Số câu", "Correct Answers"],
    'Thời gian làm bài': ["Thời gian làm bài", "ThoiGianLamBai", "Duration", "Time taken", "Thoigian"]
}
