import pandas as pd
from typing import Union
import io
from core.utils import find_column, load_standardized_data
from core import COLUMN_ALIASES

def clean_team_info(file_path_or_buffer: Union[str, io.BytesIO, io.StringIO]) -> pd.DataFrame:
    """
    Cleans the 'Thông tin thí sinh' file using robust column mapping and strict typing.
    Everything is read as String except numeric columns.
    """
    # 1. Load data (Preserves NaN for identification)
    df = load_standardized_data(file_path_or_buffer, skiprows=3)

    # 2. Detect 'Đội thi' column using Aliases
    team_col_raw = find_column(df, COLUMN_ALIASES['Đội thi'], "Đội thi")
    
    # Consistent column name for logic and UI
    if team_col_raw != "Đội thi":
        df = df.rename(columns={team_col_raw: "Đội thi"})
    
    team_col = "Đội thi"
        
    # 3. Handle Empty Team Names (Important for forward fill)
    # Ensure empty strings are NaN
    df[team_col] = df[team_col].replace('', pd.NA)
    
    # 4. Forward-fill
    df[team_col] = df[team_col].ffill()
    
    # 5. Drop empty rows
    # Drop rows where everything EXCEPT the team name is empty
    other_cols = [c for c in df.columns if c != team_col]
    df = df.dropna(subset=other_cols, how='all')
    
    # Finally drop rows with NO team name (if any at the very top)
    df = df.dropna(subset=[team_col])
    
    return df.reset_index(drop=True)
