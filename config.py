"""
Configuration module for loading environment variables and application settings.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Application configuration loaded from environment variables."""
    
    # OpenAI
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    
    # Slack
    SLACK_BOT_TOKEN: str = os.getenv("SLACK_BOT_TOKEN", "")
    SLACK_CHANNEL_ID: str = os.getenv("SLACK_CHANNEL_ID", "")
    
    # Notion
    NOTION_TOKEN: str = os.getenv("NOTION_TOKEN", "")
    NOTION_DATABASE_ID: str = os.getenv("NOTION_DATABASE_ID", "")
    
    # Google Drive
    GOOGLE_CREDENTIALS_JSON: str = os.getenv("GOOGLE_CREDENTIALS_JSON", "")
    GOOGLE_DRIVE_FOLDER_ID: str = os.getenv("GOOGLE_DRIVE_FOLDER_ID", "")
    
    # Application Settings
    POLL_INTERVAL: int = int(os.getenv("POLL_INTERVAL", "60"))
    HISTORY_FILE: Path = Path(__file__).parent / "history.json"
    
    @classmethod
    def validate(cls) -> list[str]:
        """
        Validate that all required configuration values are set.
        Returns a list of missing configuration keys.
        """
        missing = []
        
        required_vars = [
            ("OPENAI_API_KEY", cls.OPENAI_API_KEY),
            ("SLACK_BOT_TOKEN", cls.SLACK_BOT_TOKEN),
            ("SLACK_CHANNEL_ID", cls.SLACK_CHANNEL_ID),
            ("NOTION_TOKEN", cls.NOTION_TOKEN),
            ("NOTION_DATABASE_ID", cls.NOTION_DATABASE_ID),
            ("GOOGLE_CREDENTIALS_JSON", cls.GOOGLE_CREDENTIALS_JSON),
            ("GOOGLE_DRIVE_FOLDER_ID", cls.GOOGLE_DRIVE_FOLDER_ID),
        ]
        
        for name, value in required_vars:
            if not value:
                missing.append(name)
        
        return missing
    
    @classmethod
    def print_status(cls) -> None:
        """Print configuration status for debugging."""
        print("=" * 50)
        print("Configuration Status")
        print("=" * 50)
        
        configs = [
            ("OpenAI API Key", bool(cls.OPENAI_API_KEY)),
            ("Slack Bot Token", bool(cls.SLACK_BOT_TOKEN)),
            ("Slack Channel ID", bool(cls.SLACK_CHANNEL_ID)),
            ("Notion Token", bool(cls.NOTION_TOKEN)),
            ("Notion Database ID", bool(cls.NOTION_DATABASE_ID)),
            ("Google Credentials Path", bool(cls.GOOGLE_CREDENTIALS_JSON)),
            ("Google Drive Folder ID", bool(cls.GOOGLE_DRIVE_FOLDER_ID)),
        ]
        
        for name, is_set in configs:
            status = "✓ Set" if is_set else "✗ Missing"
            print(f"  {name}: {status}")
        
        print(f"  Poll Interval: {cls.POLL_INTERVAL}s")
        print("=" * 50)
