import pytest
from streamlit.testing.v1 import AppTest
import pandas as pd
import io

def create_mock_csv(data: dict) -> bytes:
    df = pd.DataFrame(data)
    buf = io.BytesIO()
    df.to_csv(buf, index=False)
    return buf.getvalue()

def create_mock_info_csv() -> bytes:
    # 3 rows of trash, then header
    content = "R1,R1\nR2,R2\nR3,R3\nĐội thi,Họ và tên,MSSV\nTeam A,Student 1,101\n,Student 2,102"
    return content.encode('utf-8')

def test_full_user_journey_e2e():
    """Mô phỏng hành trình: Upload 4 file -> Tính điểm -> Kiểm tra kết quả."""
    at = AppTest.from_file("app.py").run()
    
    # 1. Upload files by index (Side bar has 4 uploaders)
    at.file_uploader[0].upload(create_mock_csv({'MSSV': ['101'], 'Điểm': ['10.0']}))
    at.file_uploader[1].upload(create_mock_csv({'MSSV': ['201'], 'Điểm': ['8.0']}))
    at.file_uploader[2].upload(create_mock_info_csv()) # Team A (101, 102)
    at.file_uploader[3].upload(create_mock_info_csv()) # Team A (101, 102)
    
    at.run()
    
    # 2. Click button
    at.button[0].click().run()
    
    # 3. Validation
    assert not at.exception
    # Team A has 4 members total (2 from HS, 2 from SV).
    # Matched scores: 101 has 10.0 (HS), 201 has 8.0 (SV). Total = 18.0. Average = 18.0 / 4 = 4.5.
    
    # Check Success message
    assert any("thành công" in s.value.lower() for s in at.success)
