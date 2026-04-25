import pandas as pd
from core.utils import find_column
from core import COLUMN_ALIASES

def calculate_team_scores(matched_df: pd.DataFrame, original_info_df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculates team scores using alias-based column discovery.
    """
    # Find matching columns using aliases
    team_col_reg = find_column(original_info_df, COLUMN_ALIASES['Đội thi'], "Đội thi")
    team_col_matched = find_column(matched_df, COLUMN_ALIASES['Đội thi'], "Đội thi")
    
    # Standardize result column name for aggregation
    point_col = find_column(matched_df, COLUMN_ALIASES['Điểm'], "Điểm")

    # 1. Registration counts
    reg_counts = original_info_df.groupby(team_col_reg).size().reset_index(name='Tổng số thành viên')
    reg_counts = reg_counts.rename(columns={team_col_reg: 'Tên Đội'})
    
    # 2. Score aggregation
    team_stats = matched_df.groupby(team_col_matched).agg(
        Số_thành_viên_có_điểm=(point_col, lambda x: (x > 0).sum()),
        Tổng_điểm=(point_col, 'sum')
    ).reset_index()
    team_stats = team_stats.rename(columns={team_col_matched: 'Tên Đội'})
    
    # 3. Final merge
    final_df = pd.merge(reg_counts, team_stats, on='Tên Đội', how='left')
    
    final_df['Số thành viên có điểm'] = final_df['Số_thành_viên_có_điểm'].fillna(0).astype(int)
    final_df['Tổng điểm'] = final_df['Tổng_điểm'].fillna(0.0).astype(float)
    
    # Calculate average
    final_df['Điểm trung bình'] = (final_df['Tổng điểm'] / final_df['Tổng số thành viên']).round(2)
    
    # Cleanup internal names
    to_drop = ['Số_thành_viên_có_điểm', 'Tổng_điểm_y', 'Tổng_điểm_x'] # handle potential name clashes
    final_df = final_df[[c for c in final_df.columns if c not in ['Số_thành_viên_có_điểm', 'Tổng_điểm_y', 'Tổng_điểm_x']]]
    
    # Ensure specified columns are present exactly as requested
    return final_df[['Tên Đội', 'Tổng số thành viên', 'Số thành viên có điểm', 'Tổng điểm', 'Điểm trung bình']]
