"""
Utility module for safely parsing JSON strings.
"""
import json
from typing import Optional, Dict, Any

def safe_parse_json(json_string: str) -> Optional[Dict[str, Any]]:
    """
    Safely parses a JSON string into a Python dictionary.

    Handles JSONDecodeError by returning None if parsing fails.

    Args:
        json_string (str): The string to be parsed as JSON.

    Returns:
        Optional[Dict[str, Any]]: The parsed dictionary if successful, otherwise None.
    """
    try:
        return json.loads(json_string)
    except json.JSONDecodeError as e:
        print(f"JSON parsing failed: {e} for string: '{json_string}'")
        return None
    except Exception as e:
        print(f"An unexpected error occurred during JSON parsing: {e} for string: '{json_string}'")
        return None
