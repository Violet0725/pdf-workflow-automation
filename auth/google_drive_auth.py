"""
Google Drive authentication using service account credentials.
"""

import os
from pathlib import Path
from google.oauth2 import service_account
from googleapiclient.discovery import build, Resource
from googleapiclient.errors import HttpError

from config import Config

# Scopes required for reading files from Google Drive
SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]


def get_drive_service() -> Resource | None:
    """
    Authenticate with Google Drive API using service account credentials.
    
    Returns:
        Google Drive API service resource, or None if authentication fails.
    """
    credentials_path = Config.GOOGLE_CREDENTIALS_JSON
    
    if not credentials_path:
        print("[Google Drive] Error: GOOGLE_CREDENTIALS_JSON not set")
        return None
    
    # Resolve relative paths from project root
    if not os.path.isabs(credentials_path):
        credentials_path = Path(__file__).parent.parent / credentials_path
    
    if not os.path.exists(credentials_path):
        print(f"[Google Drive] Error: Credentials file not found at {credentials_path}")
        return None
    
    try:
        credentials = service_account.Credentials.from_service_account_file(
            credentials_path,
            scopes=SCOPES
        )
        
        service = build("drive", "v3", credentials=credentials)
        
        # Test the connection by getting about info
        about = service.about().get(fields="user").execute()
        user_email = about.get("user", {}).get("emailAddress", "Unknown")
        print(f"[Google Drive] Authenticated as service account")
        print(f"[Google Drive] Monitoring folder ID: {Config.GOOGLE_DRIVE_FOLDER_ID}")
        
        return service
        
    except HttpError as e:
        print(f"[Google Drive] HTTP Error during authentication: {e}")
        return None
    except Exception as e:
        print(f"[Google Drive] Error during authentication: {e}")
        return None


def test_folder_access(service: Resource) -> bool:
    """
    Test if the service account has access to the configured Drive folder.
    
    Args:
        service: Authenticated Google Drive service resource.
        
    Returns:
        True if folder is accessible, False otherwise.
    """
    if not service:
        return False
    
    try:
        folder = service.files().get(
            fileId=Config.GOOGLE_DRIVE_FOLDER_ID,
            fields="id, name"
        ).execute()
        
        print(f"[Google Drive] Folder access confirmed: {folder.get('name')}")
        return True
        
    except HttpError as e:
        if e.resp.status == 404:
            print(f"[Google Drive] Folder not found or not shared with service account")
        else:
            print(f"[Google Drive] Error accessing folder: {e}")
        return False
