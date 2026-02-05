"""
Authentication module for all external services.
"""

from .google_drive_auth import get_drive_service
from .openai_auth import get_openai_client
from .slack_auth import get_slack_client
from .notion_auth import get_notion_client

__all__ = [
    "get_drive_service",
    "get_openai_client", 
    "get_slack_client",
    "get_notion_client",
]
