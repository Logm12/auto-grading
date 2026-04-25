import pandas as pd
import io
from core.cleaner import clean_team_info

def test_clean_team_info():
    # Simulate a messy CSV file
    csv_content = """Rác 1, rác 2, rác 3
Rác 4, rác 5, rác 6
Rác 7, rác 8, rác 9
Đội thi,Họ và tên,MSSV
Đội A,Nguyễn Văn A,12345
,Nguyễn Văn B,12346
,,
Đội B,Trần Thị C,12347
,Trần Thị D,12348
,,
"""
    # Use io.StringIO to simulate a file buffer
    buffer = io.StringIO(csv_content)
    
    print("--- Original Data Simulation (as seen by pandas with skiprows=3) ---")
    raw_df = pd.read_csv(io.StringIO(csv_content), skiprows=3)
    print(raw_df)
    
    # Process
    cleaned_df = clean_team_info(io.StringIO(csv_content))
    
    print("\n--- Cleaned Data ---")
    print(cleaned_df)
    
    # Assertions
    assert "Đội thi" in cleaned_df.columns
    assert cleaned_df.loc[1, "Đội thi"] == "Đội A"
    assert cleaned_df.loc[3, "Đội thi"] == "Đội B"
    assert len(cleaned_df) == 4  # 2 members for A, 2 for B. Empty rows dropped.
    assert cleaned_df.isnull().sum().sum() == 0
    
    print("\nTEST STATUS: PASSED")

if __name__ == "__main__":
    try:
        test_clean_team_info()
    except Exception as e:
        print(f"\nTEST STATUS: FAILED")
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
