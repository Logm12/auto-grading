import pytest
import pandas as pd
import io
from core.cleaner import clean_team_info
from core.matcher import match_students
from core.scorer import calculate_team_scores

# --- TDD: EDGE CASES FOR MATCHER ---

def test_matcher_duplicate_records_in_score():
    """If a student has multiple entries in score file, take the highest score."""
    info_df = pd.DataFrame({
        'Đội thi': ['Team A'],
        'Họ và tên': ['Nguyễn Văn A'],
        'MSSV': ['123']
    })
    score_df = pd.DataFrame({
        'MSSV': ['123', '123'],
        'Điểm': [5.0, 9.0] # Two scores for same student
    })
    result = match_students(info_df, score_df)
    assert result.loc[0, 'Điểm'] == 9.0

def test_matcher_extreme_whitespace_in_names():
    """Matching should work even with multiple internal spaces."""
    info_df = pd.DataFrame({
        'Đội thi': ['Team A'],
        'Họ và tên': ['Nguyễn     Văn    A'],
        'MSSV': ['123']
    })
    score_df = pd.DataFrame({
        'HoTen': ['nguyen van a'],
        'Diem': [10.0]
    })
    result = match_students(info_df, score_df)
    assert result.loc[0, 'Điểm'] == 10.0

# --- TDD: EDGE CASES FOR SCORER ---

def test_scorer_zero_members_registered():
    """Verify that empty inputs result in an empty results dataframe without crashing."""
    reg_df = pd.DataFrame(columns=['Đội thi'])
    matched_df = pd.DataFrame(columns=['Đội thi', 'Điểm'])
    res = calculate_team_scores(matched_df, reg_df)
    assert res.empty
    assert list(res.columns) == ['Tên Đội', 'Tổng số thành viên', 'Số thành viên có điểm', 'Tổng điểm', 'Điểm trung bình']

def test_scorer_team_with_no_scores_at_all():
    """A team registered but no one matched in scores."""
    reg_df = pd.DataFrame({'Đội thi': ['Ghost Team', 'Ghost Team']})
    # Matcher returns Ghost Team entries with 0.0 points
    matched_df = pd.DataFrame({
        'Đội thi': ['Ghost Team', 'Ghost Team'],
        'Điểm': [0.0, 0.0]
    })
    res = calculate_team_scores(matched_df, reg_df)
    assert res.loc[0, 'Điểm trung bình'] == 0.0
    assert res.loc[0, 'Tổng số thành viên'] == 2

# --- INTEGRATION: FULL BACKEND PIPELINE ---

def test_full_backend_pipeline():
    # 1. Cleaner
    # Using 'Doi thi' instead of 'Doi' to match aliases
    info_content = "R,R\nR,R\nR,R\nDoi thi,Ten,ID\nTeam X,Student 1,ID1\n,Student 2,ID2"
    info_clean = clean_team_info(io.StringIO(info_content))
    
    # 2. Matcher
    score_content = pd.DataFrame({'ID': ['ID1'], 'Diem': [8.0]})
    matched = match_students(info_clean, score_content)
    
    # 3. Scorer
    final = calculate_team_scores(matched, info_clean)
    
    assert final.loc[0, 'Tổng số thành viên'] == 2
    assert final.loc[0, 'Điểm trung bình'] == 4.0 # 8.0 / 2
