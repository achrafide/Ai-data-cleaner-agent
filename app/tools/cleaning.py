import pandas as pd
from app.utils.logger import get_logger

logger = get_logger(__name__)


# =============================================================================
# INDIVIDUAL TOOLS (For Agent Use)
# =============================================================================

def fill_nulls(df: pd.DataFrame, column: str, method: str) -> pd.DataFrame:
    """Fill nulls with validation and debug logging."""
    if column not in df.columns:
        print(f"❌ fill_nulls: Column '{column}' not found")
        return df
    
    null_count_before = df[column].isnull().sum()
    print(f"🔧 fill_nulls: '{column}' has {null_count_before} nulls, method={method}")
    
    if null_count_before == 0:
        print(f"⚠️ fill_nulls: No nulls to fill in '{column}'")
        return df
    
    # Validate method matches dtype
    if method == "mean" and df[column].dtype not in ['int64', 'float64']:
        print(f"❌ fill_nulls: Cannot use mean on {df[column].dtype} column!")
        print(f"   Running convert_type first...")
        # Auto-convert to numeric
        df[column] = pd.to_numeric(df[column], errors='coerce')
        print(f"   After conversion: dtype = {df[column].dtype}")
    
    # Now fill based on method
    if method == "mean":
        fill_value = df[column].mean()
        print(f"   Filling with mean: {fill_value}")
        df[column] = df[column].fillna(fill_value)
    
    elif method == "mode":
        mode_val = df[column].mode()
        fill_value = mode_val[0] if len(mode_val) > 0 else "Unknown"
        print(f"   Filling with mode: {fill_value}")
        df[column] = df[column].fillna(fill_value)
    
    elif method == "zero":
        print(f"   Filling with zero")
        df[column] = df[column].fillna(0)
    
    else:
        print(f"⚠️ Unknown method '{method}', defaulting to mode")
        df[column] = df[column].fillna(df[column].mode()[0] if len(df[column].mode()) > 0 else "Unknown")
    
    # Verify the change
    null_count_after = df[column].isnull().sum()
    print(f"📊 fill_nulls: Nulls before={null_count_before}, after={null_count_after}")
    
    return df

def drop_nulls(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Drop rows with nulls in the specified column."""
    if column not in df.columns:
        logger.warning(f"Column '{column}' not found")
        return df
    
    before_count = len(df)
    df = df.dropna(subset=[column])
    after_count = len(df)
    
    logger.info(f"Tool: Dropped {before_count - after_count} rows with nulls in '{column}'")
    return df


def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """Remove duplicate rows with debug logging."""
    before_count = len(df)
    duplicate_count = df.duplicated().sum()
    
    print(f"\n🔧 remove_duplicates: Found {duplicate_count} duplicate rows")
    print(f"   DataFrame shape before: {df.shape}")
    
    if duplicate_count == 0:
        print(f"⚠️ remove_duplicates: No duplicates to remove")
        return df
    
    df = df.drop_duplicates()
    after_count = len(df)
    
    print(f"✅ remove_duplicates: Removed {before_count - after_count} rows")
    print(f"   DataFrame shape after: {df.shape}\n")
    
    return df

def convert_type(df: pd.DataFrame, column: str, dtype: str) -> pd.DataFrame:
    """Convert a column to the specified data type with error handling."""
    if column not in df.columns:
        print(f"❌ convert_type: Column '{column}' not found")
        return df
    
    original_dtype = df[column].dtype
    print(f"🔧 convert_type: Converting '{column}' from {original_dtype} to {dtype}")
    
    try:
        if dtype == "int64":
            # First convert to numeric (text like "thirty" becomes NaN)
            df[column] = pd.to_numeric(df[column], errors='coerce')
            # Fill NaN with 0 so we can convert to int
            df[column] = df[column].fillna(0)
            # Now convert to int
            df[column] = df[column].astype('int64')
            print(f"✅ convert_type: '{column}' converted to int64")
        
        elif dtype == "float64":
            df[column] = pd.to_numeric(df[column], errors='coerce')
            print(f"✅ convert_type: '{column}' converted to float64")
        
        elif dtype == "str":
            df[column] = df[column].astype(str)
            print(f"✅ convert_type: '{column}' converted to str")
        
        else:
            df[column] = df[column].astype(dtype)
            print(f"✅ convert_type: '{column}' converted to {dtype}")
            
    except Exception as e:
        print(f"❌ convert_type FAILED: {e}")
        print(f"   Column '{column}' sample values: {df[column].head().tolist()}")
        # Return df unchanged rather than crashing
    
    # Verify the change
    new_dtype = df[column].dtype
    print(f"📊 convert_type: Result dtype = {new_dtype}")
    
    return df


# =============================================================================
# HELPER FUNCTIONS (Internal Use)
# =============================================================================

def handle_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """
    Handles missing values by filling them with the mean or mode of the respective column.
    Bulk operation: fixes ALL columns at once.
    """
    numeric_cols = df.select_dtypes(include=['number']).columns
    categorical_cols = df.select_dtypes(include=['object', 'category']).columns
    
    for col in numeric_cols:
        if df[col].isnull().any():
            df[col] = df[col].fillna(df[col].mean())
            logger.info(f"Bulk: Filled nulls in '{col}' with mean")
    
    for col in categorical_cols:
        if df[col].isnull().any():
            mode_val = df[col].mode()
            fill_value = mode_val[0] if len(mode_val) > 0 else "Unknown"
            df[col] = df[col].fillna(fill_value)
            logger.info(f"Bulk: Filled nulls in '{col}' with mode")
    
    return df


def fix_inconsistencies(df: pd.DataFrame) -> pd.DataFrame:
    """
    Fix common data inconsistencies (trim whitespace, lowercase, etc.).
    """
    for col in df.select_dtypes(include=['object']).columns:
        df[col] = df[col].astype(str).str.strip()
        logger.info(f"Bulk: Trimmed whitespace in '{col}'")
    
    return df


# =============================================================================
# BULK CLEANER (For Manual/One-Shot Use)
# =============================================================================

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Applies ALL data cleaning operations to the DataFrame.
    Bulk operation: for manual use or when you want everything fixed at once.
    """
    logger.info("Bulk clean: Starting full cleaning pipeline")
    
    df = handle_missing_values(df)
    df = remove_duplicates(df)
    df = fix_inconsistencies(df)
    
    logger.info("Bulk clean: Completed")
    return df