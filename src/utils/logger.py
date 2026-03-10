"""
Utility module for logging routing decisions to a JSONL file.
"""
import json
import datetime
from typing import Dict, Any
from src.config import LOG_FILE_PATH

def log_route_decision(data: Dict[str, Any]) -> None:
    """
    Appends a routing decision entry to the specified JSONL log file.

    Each entry includes a timestamp and the provided data.

    Args:
        data (Dict[str, Any]): A dictionary containing the routing decision details,
                               e.g., intent, confidence, user_message, final_response.
    """
    log_entry = {
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        **data
    }
    try:
        with open(LOG_FILE_PATH, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry) + '\n')
    except IOError as e:
        print(f"Error writing to log file {LOG_FILE_PATH}: {e}")
    except Exception as e:
        print(f"An unexpected error occurred during logging: {e}")
