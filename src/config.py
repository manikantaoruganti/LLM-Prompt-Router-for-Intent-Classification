"""
Configuration module for the LLM Prompt Router.
Loads environment variables and defines application settings.
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# OpenAI API Key
OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY environment variable not set.")

# LLM Model Name
MODEL_NAME: str = os.getenv("MODEL_NAME", "gpt-4o-mini")

# Application Port
APP_PORT: int = int(os.getenv("APP_PORT", 8000))

# Log file path
LOG_FILE_PATH: str = os.getenv("LOG_FILE_PATH", "logs/route_log.jsonl")
