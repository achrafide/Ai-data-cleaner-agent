from app.tools.cleaning import (
    fill_nulls,
    drop_nulls,
    remove_duplicates,
    convert_type,
    clean_data
)

def get_tools():
    """Returns a DICTIONARY mapping tool names to function objects."""
    return {
        "fill_nulls": fill_nulls,              # ← Map name to function
        "drop_nulls": drop_nulls,
        "remove_duplicates": remove_duplicates,
        "convert_type": convert_type
    }

def get_allowed_tools():
    """Returns a SET of allowed tool names (for validation)."""
    return {
        "fill_nulls",
        "drop_nulls",
        "remove_duplicates",
        "convert_type"
    }

def get_bulk_cleaner():
    """Return the bulk cleaner for manual use"""
    return clean_data