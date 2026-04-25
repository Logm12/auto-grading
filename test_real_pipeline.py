import pandas as pd
from core.cleaner import clean_team_info
from core.matcher import match_students
from core.utils import load_standardized_data, find_column
from core import COLUMN_ALIASES

def test_real_files():
    print("--- 🔍 KIỂM THỬ TRÊN DỮ LIỆU THỰC TẾ (CROSS-MATCH) ---")
    
    try:
        # TRACK: Học sinh
        info_hs = clean_team_info('pupil_information.xlsx')
        score_hs = load_standardized_data('pupil_score.xlsx')
        matched_hs, stats_hs = match_students(info_hs, score_hs)
        print(f"\n[Học sinh] Khớp: {stats_hs['matched']}/{stats_hs['total_registered']}")

        # TRACK: Sinh viên
        info_sv = clean_team_info('student_information.xlsx')
        score_sv = load_standardized_data('student_score.xlsx')
        matched_sv, stats_sv = match_students(info_sv, score_sv)
        print(f"[Sinh viên] Khớp: {stats_sv['matched']}/{stats_sv['total_registered']}")

        # Nếu còn n người không khớp ở Sinh viên, hãy xem họ là ai
        if stats_sv['unmatched'] > 0:
            print("\n  - Ví dụ Sinh viên không khớp:")
            name_col = find_column(matched_sv, COLUMN_ALIASES['Họ Tên'], 'Họ Tên')
            mssv_col = find_column(matched_sv, COLUMN_ALIASES['MSSV'], 'MSSV')
            unmatched = matched_sv[matched_sv['Điểm'] == 0][[name_col, mssv_col]].head(5)
            print(unmatched)

        print("\n✅ KIỂM THỬ HOÀN TẤT")

    except Exception as e:
        print(f"\n❌ LỖI: {str(e)}")

if __name__ == "__main__":
    test_real_files()
