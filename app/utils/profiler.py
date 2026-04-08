# app/utils/profiler.py

import pandas as pd

def detect_missing_values(df):
    """
    Detects missing values in the DataFrame.
    """
    # ← Convert numpy int to Python int
    return {col: int(count) for col, count in df.isnull().sum().items()}

def detect_data_types(df):
    """
    Detects data types of columns in the DataFrame.
    """
    # ← Convert numpy dtype to string
    return {col: str(dtype) for col, dtype in df.dtypes.items()}

def detect_anomalies(df, threshold=3):
    """
    Detects anomalies in numeric columns using Z-score method.
    """
    numeric_cols = df.select_dtypes(include=['number']).columns
    anomalies = {}
    
    for col in numeric_cols:
        z_scores = (df[col] - df[col].mean()) / df[col].std()
        # ← Convert numpy types to Python native types
        anomalies[col] = {
            str(k): float(v) if pd.notna(v) else None 
            for k, v in z_scores[abs(z_scores) > threshold].to_dict().items()
        }
    
    return anomalies
    
    return profile  

def detect_duplicates(df):
    """Detect duplicate rows in the DataFrame."""
    duplicate_count = df.duplicated().sum()
    return int(duplicate_count)  # Convert numpy int to Python int

def profile_dataset(df):
    """Profile with explicit duplicate warnings."""
    missing = detect_missing_values(df)
    duplicates = detect_duplicates(df)
    
    profile = {
        "missing_values": missing,
        "data_types": detect_data_types(df),
        "duplicate_rows": duplicates,
        "anomalies": detect_anomalies(df),
        # ← ADD THIS: Force agent to notice duplicates
        "DUPLICATE_WARNING": "⚠️ MUST FIX: Remove duplicates before any other action!" if duplicates > 0 else "✅ No duplicates",
        "EXIT_CRITERIA": {
            "can_finish": duplicates == 0 and all(v == 0 for v in missing.values()),
            "blocking_issues": [] if duplicates == 0 else ["duplicate_rows"],
        }
    }
    
    return profile
    
    return profile