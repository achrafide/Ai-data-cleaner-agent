# app/tools/transform.py

import pandas as pd

def convert_types(df):
    """
    Converts columns to more efficient types if possible.
    
    Args:
        df (pd.DataFrame): The DataFrame to transform.
    
    Returns:
        pd.DataFrame: The transformed DataFrame with type conversions applied.
    """
    for col in df.columns:
        if col == 'date':
            df[col] = pd.to_datetime(df[col])
        elif col == 'id':
            try:
                df[col] = df[col].astype('int')
            except ValueError:
                pass
        # Add more type conversions as needed
    
    return df

def normalize_values(df):
    """
    Normalizes values in the DataFrame to a common scale if possible.
    
    Args:
        df (pd.DataFrame): The DataFrame to transform.
    
    Returns:
        pd.DataFrame: The transformed DataFrame with normalized values.
    """
    for col in df.select_dtypes(include=['number']).columns:
        df[col] = (df[col] - df[col].min()) / (df[col].max() - df[col].min())
    
    return df

def feature_adjustments(df):
    """
    Applies feature adjustments such as creating new features or dropping unnecessary ones.
    
    Args:
        df (pd.DataFrame): The DataFrame to transform.
    
    Returns:
        pd.DataFrame: The transformed DataFrame with feature adjustments applied.
    """
    # Example: Create a new feature
    if 'age' in df.columns and 'year_of_birth' in df.columns:
        df['age'] = 2023 - df['year_of_birth']
    
    # Drop unnecessary features
    df = df.drop(columns=['year_of_birth'], errors='ignore')
    
    return df

def transform_data(df):
    """
    Applies all data transformation operations to the DataFrame.
    
    Args:
        df (pd.DataFrame): The DataFrame to transform.
    
    Returns:
        pd.DataFrame: The transformed DataFrame.
    """
    df = convert_types(df)
    df = normalize_values(df)
    df = feature_adjustments(df)
    
    return df