# app/agent/validator.py

import pandas as pd
from app.tools.registry import get_tools
from app.utils.logger import get_logger

logger = get_logger(__name__)

allowed_tools = get_tools()


def check_tool_exists(df, action, allowed_tools):
    """Check if the requested tool is in the allowed list."""
    # ← First param is df (even if unused), second is action
    action_name = action.get('action')  # Now correctly accesses the decision dict
    
    logger.debug(f"Validator: Checking if '{action_name}' is allowed")
    
    if action_name is None:
        return False, "Action name is None - invalid decision structure"
    
    if action_name not in allowed_tools:
        return False, f"Tool '{action_name}' is not allowed."
    
    logger.debug(f"Validator: Tool '{action_name}' is allowed")
    return True, None


def check_parameters(df, action, allowed_tools):
    """Check if required columns exist and have correct types."""
    params = action.get('parameters', {})
    column = params.get('column')
    
    if column and column not in df.columns:
        return False, f"Column '{column}' does not exist in DataFrame."
    
    return True, None


def reject_unsafe_actions(df, action, allowed_tools):
    """Check for potentially dangerous operations."""
    action_name = action.get('action')
    params = action.get('parameters', {})
    
    # Example: Don't drop columns with >50% nulls
    if action_name == 'drop_nulls':
        column = params.get('column')
        if column and column in df.columns:
            if df[column].isnull().sum() > len(df) * 0.5:
                return False, f"Cannot drop '{column}': too many null values."
    
    return True, None


def validate_action(df, action, allowed_tools):
    """Run all validation checks including done validation."""
    
    # FIRST: Check if "done" is valid
    is_done_valid, done_message = validate_done_action(df, action, allowed_tools)
    if not is_done_valid:
        return False, done_message
    
    # THEN: Run standard checks for non-done actions
    if action.get('action') != 'done':
        for check_function in [check_tool_exists, check_parameters, reject_unsafe_actions]:
            success, message = check_function(df, action, allowed_tools)
            if not success:
                return False, message
    
    return True, None

def validate_done_action(df, action, allowed_tools):
    """
    Special validation for "done" action.
    Blocks "done" if data still has issues.
    """
    if action.get('action') != 'done':
        return True, None  # Not a "done" action, skip this check
    
    # Check if data is actually clean
    missing = df.isnull().sum().sum()
    duplicates = df.duplicated().sum()
    
    if duplicates > 0:
        return False, f"Cannot finish: {duplicates} duplicate rows still exist"
    
    if missing > 0:
        return False, f"Cannot finish: {missing} missing values still exist"
    
    return True, None  # Data is actually clean, "done" is valid