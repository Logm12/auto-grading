import pandas as pd
from core.matcher import match_students
from core.scorer import calculate_team_scores

def test_scenarios():
    print("=== RUNNING TEST SCENARIOS ===")
    
    # --- SCENARIO 1: Smart Matching by Name ---
    print("\nScenario 1: Match by Name")
    info_df = pd.DataFrame({
        'Đội thi': ['Team A', 'Team A'],
        'Họ và tên': ['NGUYÊN VAN A', 'Trần Thị B'],
        'MSSV': ['123', '456']
    })
    
    # Score file uses 'Name' instead of 'Họ và tên' and has no MSSV for students
    # Also has some noise like extra spaces
    score_df = pd.DataFrame({
        'Name': [' nguyen van a ', 'Unknown Student'],
        'Điểm': [10.0, 5.0]
    })
    
    matched = match_students(info_df, score_df)
    print("Matched DataFrame:")
    print(matched)
    
    # Assertions for Scenario 1
    # 'NGUYÊN VAN A' (Normalized) should match ' nguyen van a '
    target_score = matched.loc[matched['Họ và tên'] == 'NGUYÊN VAN A', 'Điểm'].values[0]
    assert target_score == 10.0, f"Expected 10.0, got {target_score}"
    print("Scenario 1 Result: SUCCESS")

    # --- SCENARIO 2: Team scoring with registered count ---
    print("\nScenario 2: Team Average Scorer")
    # Team Registration (5 people)
    reg_df = pd.DataFrame({
        'Đội thi': ['Team Alpha'] * 5,
        'Họ và tên': ['S1', 'S2', 'S3', 'S4', 'S5']
    })
    
    # Matched results (only 4 people have non-zero points)
    matched_results = pd.DataFrame({
        'Đội thi': ['Team Alpha'] * 5,
        'Họ và tên': ['S1', 'S2', 'S3', 'S4', 'S5'],
        'Điểm': [10.0, 10.0, 10.0, 10.0, 0.0]  # S5 didn't participate/matched
    })
    
    summary = calculate_team_scores(matched_results, reg_df)
    print("Team Summary:")
    print(summary)
    
    # Assertions for Scenario 2
    alpha_row = summary[summary['Tên Đội'] == 'Team Alpha']
    assert alpha_row['Tổng số thành viên'].values[0] == 5
    assert alpha_row['Số thành viên có điểm'].values[0] == 4
    assert alpha_row['Điểm trung bình'].values[0] == 8.0, f"Expected 8.0, got {alpha_row['Điểm trung bình'].values[0]}"
    print("Scenario 2 Result: SUCCESS")

if __name__ == "__main__":
    try:
        test_scenarios()
    except Exception as e:
        print(f"\nTESTS FAILED: {e}")
        import traceback
        traceback.print_exc()
