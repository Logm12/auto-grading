import pandas as pd
import re
from typing import Union, List, Optional, Any
from core.utils import find_column, clean_id, standardize_text
from core import COLUMN_ALIASES

def match_students(info_df: pd.DataFrame, score_df: pd.DataFrame) -> tuple:
    """
    Chiến lược Khớp Chéo (Cross-Matching) để xử lý việc điền nhầm cột.
    """
    students = info_df.copy()
    scores = score_df.copy()
    stats = {"total_registered": len(students), "matched": 0, "unmatched": 0}

    # 1. Lấy danh sách tất cả các cột của cả 2 bên
    info_cols = students.columns.tolist()
    score_cols = scores.columns.tolist()
    
    try:
        point_col_score = find_column(scores, COLUMN_ALIASES['Điểm'], 'Điểm')
    except ValueError:
        students['Điểm'] = 0.0
        return students, stats

    # 2. Xác định các tập hợp cột theo chức năng
    def get_cols(cols, alias_key):
        aliases = [str(a).lower().strip().replace(' ', '') for a in COLUMN_ALIASES[alias_key]]
        return [c for c in cols if str(c).lower().strip().replace(' ', '') in aliases]

    # Cột định danh (MSSV, Username, Phone...)
    id_aliases = get_cols(info_cols, 'MSSV') + get_cols(info_cols, 'Số điện thoại') + get_cols(info_cols, 'Email')
    score_id_cols = get_cols(score_cols, 'MSSV') + get_cols(score_cols, 'Số điện thoại') + get_cols(score_cols, 'Email') + get_cols(score_cols, 'Họ Tên') 
    # ^ Lưu ý: Thêm 'Họ Tên' vào Score ID vì thực tế HoTen đang chứa ID

    # Cột tên thật
    name_aliases = get_cols(info_cols, 'Họ Tên')
    score_name_cols = get_cols(score_cols, 'Họ Tên')

    # 3. Khởi tạo
    students['Điểm'] = pd.NA
    students['_orig_index'] = students.index

    # 4. CHUYẾN THUẬT 1: KHỚP MÃ (ID MATCHING)
    # Thử mọi tổ hợp ID (Info) với mọi cột trong Score
    for ic in id_aliases:
        for sc in score_id_cols:
            mask_unmatched = students['Điểm'].isna()
            if not mask_unmatched.any(): break
            
            to_match = students[mask_unmatched].copy()
            to_match['_key'] = to_match[ic].apply(clean_id)
            scores['_key'] = scores[sc].apply(clean_id)
            
            to_match = to_match[to_match['_key'] != ""]
            if to_match.empty: continue
            
            result = pd.merge(to_match[['_orig_index', '_key']], scores[['_key', point_col_score]], on='_key', how='inner')
            if not result.empty:
                result = result.sort_values(point_col_score, ascending=False).drop_duplicates(subset=['_orig_index'])
                students.loc[result['_orig_index'], 'Điểm'] = result[point_col_score].values

    # 5. CHIẾN THUẬT 2: KHỚP TÊN (NAME MATCHING)
    # Nếu vẫn chưa khớp, thử khớp Tên (Info) với Tên (Score)
    for ic in name_aliases:
        for sc in score_name_cols:
            mask_unmatched = students['Điểm'].isna()
            if not mask_unmatched.any(): break
            
            to_match = students[mask_unmatched].copy()
            to_match['_key'] = to_match[ic].apply(standardize_text)
            scores['_key'] = scores[sc].apply(standardize_text)
            
            to_match = to_match[to_match['_key'] != ""]
            if to_match.empty: continue
            
            result = pd.merge(to_match[['_orig_index', '_key']], scores[['_key', point_col_score]], on='_key', how='inner')
            if not result.empty:
                result = result.sort_values(point_col_score, ascending=False).drop_duplicates(subset=['_orig_index'])
                # Chỉ gán nếu Tên khớp có độ tin cậy nhất định (ở đây ta dùng khớp tuyệt đối sau chuẩn hóa)
                students.loc[result['_orig_index'], 'Điểm'] = result[point_col_score].values

    # 6. Dọn dẹp và thống kê
    students['Điểm'] = pd.to_numeric(students['Điểm'], errors='coerce').fillna(0.0).astype(float)
    stats['matched'] = int((students['Điểm'] > 0).sum())
    stats['unmatched'] = stats['total_registered'] - stats['matched']
    
    del students['_orig_index']
    return students, stats
