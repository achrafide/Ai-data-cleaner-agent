# app/utils/logger.py

from datetime import datetime
import datetime
import json
import os
import logging
from pathlib import Path

def get_logger(name: str):
    return logging.getLogger(name)

def log_action(step, message, decision):
    """
    Logs an action with a timestamp.
    
    Args:
        step (str): The step in the process.
        message (str): A message describing the action.
        decision (dict): The decision made by the agent.
    """
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = {
        "timestamp": timestamp,
        "step": step,
        "message": message,
        "decision": decision or {}
    }
    
    with open("logs/agent_log.json", "a") as f:
                f.write(json.dumps(log_entry) + "\n")  

def log_error(action, error_message):
    """
    Logs an error with a timestamp.
    
    Args:
        action (dict): The action that caused the error.
        error_message (str): A message describing the error.
    """
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = {
        "timestamp": timestamp,
        "action": action,
        "error_message": error_message
    }
    
    with open("logs/agent_error_log.json", "a") as f:
                        f.write(json.dumps(log_entry) + "\n")  


def setup_logging():
    """
    Sets up the logging directory.
    """
    os.makedirs("logs", exist_ok=True)
    
def _write_log(step: str, message: str, decision: dict = None, level: str = "INFO"):
    """Internal helper to write JSONL logs"""
    log_dir = Path("data/logs/")
    log_dir.mkdir(parents=True, exist_ok=True)
    
    log_entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "step": step,
        "message": message,
        "action": decision or {}
    }
    
    # Write to JSONL file
    log_file = log_dir / f"agent_{datetime.now().strftime('%Y%m%d')}.jsonl"
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(log_entry, default=str) + "\n")
    
    # Also print to console
    print(f"[{level}] {step}: {message}")


