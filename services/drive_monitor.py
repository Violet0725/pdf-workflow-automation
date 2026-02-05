"""
Google Drive folder monitoring and file download service.
"""

import io
from dataclasses import dataclass
from googleapiclient.discovery import Resource
from googleapiclient.http import MediaIoBaseDownload
from googleapiclient.errors import HttpError

from config import Config


@dataclass
class DriveFile:
    """Represents a file from Google Drive."""
    id: str
    name: str
    mime_type: str
    created_time: str
    size: int | None = None


def list_pdf_files(service: Resource) -> list[DriveFile]:
    """
    List all PDF files in the configured Google Drive folder.
    
    Args:
        service: Authenticated Google Drive service.
        
    Returns:
        List of DriveFile objects for PDF files in the folder.
    """
    if not service:
        print("[Drive Monitor] Error: No Drive service provided")
        return []
    
    folder_id = Config.GOOGLE_DRIVE_FOLDER_ID
    
    try:
        # Query for PDF files in the specified folder
        query = f"'{folder_id}' in parents and mimeType='application/pdf' and trashed=false"
        
        results = service.files().list(
            q=query,
            spaces='drive',
            fields='files(id, name, mimeType, createdTime, size)',
            orderBy='createdTime desc',
            pageSize=100
        ).execute()
        
        files = results.get('files', [])
        
        drive_files = [
            DriveFile(
                id=f['id'],
                name=f['name'],
                mime_type=f['mimeType'],
                created_time=f['createdTime'],
                size=int(f.get('size', 0)) if f.get('size') else None
            )
            for f in files
        ]
        
        return drive_files
        
    except HttpError as e:
        print(f"[Drive Monitor] HTTP Error listing files: {e}")
        return []
    except Exception as e:
        print(f"[Drive Monitor] Error listing files: {e}")
        return []


def download_file(service: Resource, file_id: str) -> bytes | None:
    """
    Download a file from Google Drive.
    
    Args:
        service: Authenticated Google Drive service.
        file_id: ID of the file to download.
        
    Returns:
        File contents as bytes, or None if download fails.
    """
    if not service:
        print("[Drive Monitor] Error: No Drive service provided")
        return None
    
    try:
        request = service.files().get_media(fileId=file_id)
        
        # Download to a BytesIO buffer
        buffer = io.BytesIO()
        downloader = MediaIoBaseDownload(buffer, request)
        
        done = False
        while not done:
            status, done = downloader.next_chunk()
            if status:
                progress = int(status.progress() * 100)
                print(f"[Drive Monitor] Download progress: {progress}%")
        
        buffer.seek(0)
        content = buffer.read()
        
        print(f"[Drive Monitor] Downloaded {len(content)} bytes")
        
        return content
        
    except HttpError as e:
        print(f"[Drive Monitor] HTTP Error downloading file: {e}")
        return None
    except Exception as e:
        print(f"[Drive Monitor] Error downloading file: {e}")
        return None


def get_new_files(service: Resource, processed_ids: set[str]) -> list[DriveFile]:
    """
    Get list of new PDF files that haven't been processed yet.
    
    Args:
        service: Authenticated Google Drive service.
        processed_ids: Set of file IDs that have already been processed.
        
    Returns:
        List of new DriveFile objects to process.
    """
    all_files = list_pdf_files(service)
    
    new_files = [f for f in all_files if f.id not in processed_ids]
    
    if new_files:
        print(f"[Drive Monitor] Found {len(new_files)} new PDF file(s)")
    
    return new_files
