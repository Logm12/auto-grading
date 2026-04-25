import os
import sys
import streamlit.web.cli as stcli

def handler(event, context):
    # Thiết lập tham số cho streamlit
    sys.argv = [
        "streamlit",
        "run",
        "app.py",
        "--server.port=8501",
        "--server.address=0.0.0.0"
    ]
    # Khởi chạy streamlit (Kỹ thuật này dùng để wrapper streamlit vào serverless)
    # Lưu ý: Vercel có thể gặp lỗi session vì streamlit cần websocket
    sys.exit(stcli.main())

if __name__ == "__main__":
    handler(None, None)
