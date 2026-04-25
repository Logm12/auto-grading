import pandas as pd
from unidecode import unidecode
from typing import List, Optional, Union
import io
import re
import numpy as np
from core import COLUMN_ALIASES, NUMERIC_ALIASES

def standardize_text(text: str) -> str:
    """Chuẩn hóa văn bản: viết thường, bỏ dấu, bỏ khoảng trắng thừa."""
    if pd.isna(text): 
        return ""
    text = str(text)
    # Loại bỏ dấu và viết thường
    text = unidecode(text).lower()
    # Loại bỏ toàn bộ khoảng trắng để so sánh chính xác nhất
    return re.sub(r'\s+', '', text)

def clean_id(text: str) -> str:
    """Chuẩn hóa ID (MSSV, SĐT): Bỏ .0, giữ lại chữ và số, bỏ số 0 ở đầu."""
    if pd.isna(text):
        return ""
    text = str(text).strip().lower()
    # Loại bỏ .0 ở cuối (thường do Excel/Pandas)
    if text.endswith('.0'):
        text = text[:-2]
    # Chỉ giữ lại ký tự alphanumeric (chữ và số)
    text = re.sub(r'[^a-z0-9]', '', text)
    # Loại bỏ số 0 ở đầu để tránh lệch giữa "0123" và "123"
    return text.lstrip('0')

def find_column(df: pd.DataFrame, aliases: List[str], required_name_for_error: str) -> str:
    """Tìm cột dựa trên Alias."""
    # Khi tìm cột, chúng ta cần chuẩn hóa tên cột (nhưng vẫn giữ khoảng trắng để đỡ nhầm)
    def std_col(t): return unidecode(str(t)).lower().strip()
    
    col_map = {std_col(col): col for col in df.columns}
    std_aliases = [std_col(a) for a in aliases]
    
    for std_alias in std_aliases:
        if std_alias in col_map:
            return col_map[std_alias]
            
    raise ValueError(f"Không tìm thấy cột '{required_name_for_error}'. Vui lòng kiểm tra lại file.")

def load_standardized_data(file_path_or_buffer: Union[str, io.BytesIO], skiprows: int = 0) -> pd.DataFrame:
    """Nạp dữ liệu với kiểu String mặc định và xử lý Numeric."""
    try:
        if isinstance(file_path_or_buffer, str):
            if file_path_or_buffer.lower().endswith('.csv'):
                df = pd.read_csv(file_path_or_buffer, skiprows=skiprows, dtype=str)
            else:
                df = pd.read_excel(file_path_or_buffer, skiprows=skiprows, dtype=str)
        else:
            try:
                df = pd.read_excel(file_path_or_buffer, skiprows=skiprows, dtype=str)
            except Exception:
                if hasattr(file_path_or_buffer, 'seek'):
                    file_path_or_buffer.seek(0)
                df = pd.read_csv(file_path_or_buffer, skiprows=skiprows, dtype=str)

        # Xử lý các cột số thực
        for canonical_name, aliases in NUMERIC_ALIASES.items():
            try:
                actual_col = find_column(df, aliases, canonical_name)
                df[actual_col] = pd.to_numeric(df[actual_col], errors='coerce').fillna(0.0).astype(float)
            except ValueError:
                continue
        
        # Làm sạch chuỗi cơ bản, giữ NaN
        df = df.replace(['nan', 'None', 'NaN', 'NAN'], np.nan)
        return df
    except Exception as e:
        raise RuntimeError(f"Lỗi khi đọc file: {str(e)}")

def sanitize_for_ui(df: pd.DataFrame) -> pd.DataFrame:
    """Chuẩn hóa hiển thị lên Streamlit."""
    new_df = df.copy()
    all_numeric_fields = [item for sublist in NUMERIC_ALIASES.values() for item in sublist]
    std_numeric_fields = [unidecode(str(a)).lower().strip() for a in all_numeric_fields]
        
    for col in new_df.columns:
        std_name = unidecode(str(col)).lower().strip()
        if std_name in std_numeric_fields:
            new_df[col] = pd.to_numeric(new_df[col], errors='coerce').fillna(0.0).astype(float)
        else:
            new_df[col] = new_df[col].apply(lambda x: "" if pd.isna(x) else str(x).strip()).astype(str)
            
    return new_df
