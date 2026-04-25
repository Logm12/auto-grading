import pytest
from streamlit.testing.v1 import AppTest
import pandas as pd
import io

def test_app_renders():
    """Test if the app renders with correct Vietnamese labels (emoji-free)."""
    at = AppTest.from_file("app.py").run()
    assert not at.exception
    assert at.title[0].value == "Phần mềm Tổng hợp Điểm Đội thi"
    # Sidebar headers
    assert "Tải lên dữ liệu" in at.sidebar.header[0].value

def test_app_warning_missing_files():
    """Test if warning appears when calculate button is pressed without files."""
    at = AppTest.from_file("app.py", default_timeout=30).run()
    # Find the button and click
    at.button[0].click().run()
    # Check for warning message
    assert "Vui lòng tải lên đầy đủ cả 4 file dữ liệu trước khi tính điểm." in at.warning[0].value

def test_app_button_label():
    """Verify the button label."""
    at = AppTest.from_file("app.py").run()
    assert at.button[0].label == "Tính Điểm Đội Thi"
