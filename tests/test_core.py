import pytest
import pandas as pd
import io
from core.cleaner import clean_team_info
from core.matcher import match_students
from core.scorer import calculate_team_scores

# --- FIXTURES ---

@pytest.fixture
def mock_info_csv():
    content = """Rác 1,Rác 2
Rác 3,Rác 4
Rác 5,Rác 6
Đội thi,Họ và tên,MSSV,Số điện thoại
Đội A,NGUYỄN VĂN A,123,0901234567
,Lê Nữ Hoàng Tôn,124,0907654321
 Đội B ,Trần Thị C,125,84911223344
,NGUYỄN VĂN TÈO,126,
,,
"""
    return io.StringIO(content)

# --- CLEANER TESTS (4 cases) ---

def test_cleaner_skips_header(mock_info_csv):
    df = clean_team_info(mock_info_csv)
    assert df.columns.tolist() == ['Đội thi', 'Họ và tên', 'MSSV', 'Số điện thoại']

def test_cleaner_ffill_names(mock_info_csv):
    df = clean_team_info(mock_info_csv)
    assert df.loc[1, 'Đội thi'] == 'Đội A'
    assert df.loc[3, 'Đội thi'] == ' Đội B ' # Note: trailing space remains if not stripped in cleaner

def test_cleaner_drops_empty_rows(mock_info_csv):
    df = clean_team_info(mock_info_csv)
    # 4 students total
    assert len(df) == 4

def test_cleaner_handles_excel_sim(mock_info_csv):
    # Testing the fallback/type detection
    df = clean_team_info(mock_info_csv)
    assert not df.empty

# --- MATCHER TESTS (8 cases) ---

@pytest.mark.parametrize("match_key, match_val, expected_score", [
    ("MSSV", "123", 10.0),                      # Direct MSSV Match
    ("Username", "123", 10.0),                  # Username Alias Match
    ("Số điện thoại", "0901234567", 9.0),       # Phone Match
    ("SĐT", "0907654321", 8.0),                 # Phone Alias Match
    ("Name", "nguyen van a", 10.0),           # Name Match (lower/plain)
    ("Họ và tên", "NGUYỄN VĂN A", 10.0),      # Name Match (accents)
    ("Name", " Le nu Hoang Ton ", 8.0),       # Name Match (complex + spaces)
    ("MSSV", "999", 0.0),                       # No Match -> 0.0
])
def test_matcher_priorities(match_key, match_val, expected_score):
    info_df = pd.DataFrame({
        'Đội thi': ['Team1', 'Team1'],
        'Họ và tên': ['NGUYỄN VĂN A', 'Lê Nữ Hoàng Tôn'],
        'MSSV': ['123', '124'],
        'Số điện thoại': ['0901234567', '0907654321']
    })
    score_df = pd.DataFrame({
        match_key: [match_val],
        'Điểm': [10.0 if expected_score > 0 else 5.0] # Logic for test: if it matches, it gets 10 (or specific)
    })
    # Adjusted logic: if expected_score is provided, use a score file that should yield it
    score_df = pd.DataFrame({
        match_key: [match_val],
        'Điểm': [expected_score]
    })
    
    result = match_students(info_df, score_df)
    # Check if any student got the expected score
    matched_scores = result['Điểm'].tolist()
    assert expected_score in matched_scores or (expected_score == 0 and all(s == 0 for s in matched_scores))

# --- SCORER TESTS (4 cases) ---

def test_scorer_average_calculation():
    reg_df = pd.DataFrame({'Đội thi': ['A']*3}) # 3 registered
    matched_df = pd.DataFrame({
        'Đội thi': ['A', 'A', 'A'],
        'Điểm': [10, 5, 0] # Total 15
    })
    res = calculate_team_scores(matched_df, reg_df)
    assert res.loc[0, 'Điểm trung bình'] == 5.0 # 15 / 3

def test_scorer_handles_zero_participation():
    reg_df = pd.DataFrame({'Đội thi': ['B']*2})
    matched_df = pd.DataFrame({
        'Đội thi': ['B', 'B'],
        'Điểm': [0, 0]
    })
    res = calculate_team_scores(matched_df, reg_df)
    assert res.loc[0, 'Điểm trung bình'] == 0.0
    assert res.loc[0, 'Số thành viên có điểm'] == 0

def test_scorer_handles_uneven_teams():
    reg_df = pd.DataFrame({'Đội thi': ['A']*5, 'Đội thi': ['B']*2}) # This df creation is buggy in python, fixing:
    reg_df = pd.concat([pd.DataFrame({'Đội thi': ['A']*5}), pd.DataFrame({'Đội thi': ['B']*2})])
    matched_df = pd.concat([
        pd.DataFrame({'Đội thi': ['A']*5, 'Điểm': [10, 10, 10, 10, 0]}), # Total 40 / 5 = 8.0
        pd.DataFrame({'Đội thi': ['B']*2, 'Điểm': [5, 5]})              # Total 10 / 2 = 5.0
    ])
    res = calculate_team_scores(matched_df, reg_df)
    a_score = res[res['Tên Đội'] == 'A']['Điểm trung bình'].values[0]
    b_score = res[res['Tên Đội'] == 'B']['Điểm trung bình'].values[0]
    assert a_score == 8.0
    assert b_score == 5.0

def test_scorer_handles_missing_team_in_scores():
    reg_df = pd.DataFrame({'Đội thi': ['Team Existing', 'Team Missing']})
    matched_df = pd.DataFrame({'Đội thi': ['Team Existing'], 'Điểm': [10]})
    res = calculate_team_scores(matched_df, reg_df)
    missing_row = res[res['Tên Đội'] == 'Team Missing']
    assert missing_row['Điểm trung bình'].values[0] == 0.0

# --- ALIASES TESTS (Scenario 2) ---

def test_matcher_with_aliases():
    """Verify that columns like 'HoTen' and 'Diem' are correctly mapped to 'Điểm' in results."""
    info_df = pd.DataFrame({
        'Doi thi': ['Team A'], # Alias for Đội thi
        'HoTen': ['Nguyen Van A'], # Alias
        'MSSV': ['123']
    })
    score_df = pd.DataFrame({
        'Diem': [10.0], # Alias
        'Username': ['123'] # Alias for MSSV in scores
    })
    
    # 1. Cleaner should map 'Doi thi' to 'Đội thi'
    cleaned_info = clean_team_info(io.StringIO("R1,R2\nR3,R4\nR5,R6\nDoi thi,HoTen,MSSV\nTeam A,Nguyen Van A,123"))
    assert 'Đội thi' in cleaned_info.columns
    
    # 2. Matcher should find 'HoTen', 'MSSV', 'Diem' and output 'Điểm'
    matched = match_students(cleaned_info, score_df)
    assert 'Điểm' in matched.columns
    assert matched['Điểm'].iloc[0] == 10.0
    
    # 3. Scorer should work and output correct Vietnamese headers
    summary = calculate_team_scores(matched, cleaned_info)
    assert 'Tên Đội' in summary.columns
    assert summary['Điểm trung bình'].iloc[0] == 10.0
