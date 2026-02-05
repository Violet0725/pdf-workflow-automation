"""
History tracking service to prevent duplicate processing.

Maintains a JSON file with processed file IDs and metadata.
"""

import json
from datetime import datetime
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Any

from config import Config


@dataclass
class ProcessedFile:
    """Record of a processed file."""
    file_id: str
    filename: str
    processed_at: str
    success: bool
    notion_url: str | None = None
    error: str | None = None
    
    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> "ProcessedFile":
        return cls(**data)


class HistoryTracker:
    """
    Tracks processed files to prevent duplicate processing.
    
    Stores history in a JSON file with the following structure:
    {
        "processed_files": {
            "file_id_1": { ... ProcessedFile data ... },
            "file_id_2": { ... ProcessedFile data ... }
        },
        "last_updated": "ISO timestamp"
    }
    """
    
    def __init__(self, history_file: Path | None = None):
        """
        Initialize the history tracker.
        
        Args:
            history_file: Path to history JSON file (uses config default if not provided).
        """
        self.history_file = history_file or Config.HISTORY_FILE
        self._history: dict[str, ProcessedFile] = {}
        self._load()
    
    def _load(self) -> None:
        """Load history from JSON file."""
        if not self.history_file.exists():
            print(f"[History] No history file found, starting fresh")
            self._history = {}
            return
        
        try:
            with open(self.history_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            processed = data.get("processed_files", {})
            self._history = {
                file_id: ProcessedFile.from_dict(record)
                for file_id, record in processed.items()
            }
            
            print(f"[History] Loaded {len(self._history)} processed file records")
            
        except json.JSONDecodeError as e:
            print(f"[History] Warning: Corrupted history file, starting fresh: {e}")
            self._history = {}
        except Exception as e:
            print(f"[History] Error loading history: {e}")
            self._history = {}
    
    def _save(self) -> None:
        """Save history to JSON file."""
        try:
            data = {
                "processed_files": {
                    file_id: record.to_dict()
                    for file_id, record in self._history.items()
                },
                "last_updated": datetime.utcnow().isoformat()
            }
            
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
                
        except Exception as e:
            print(f"[History] Error saving history: {e}")
    
    def is_processed(self, file_id: str) -> bool:
        """
        Check if a file has already been processed.
        
        Args:
            file_id: Google Drive file ID.
            
        Returns:
            True if file has been processed, False otherwise.
        """
        return file_id in self._history
    
    def get_processed_ids(self) -> set[str]:
        """
        Get set of all processed file IDs.
        
        Returns:
            Set of file IDs that have been processed.
        """
        return set(self._history.keys())
    
    def mark_processed(
        self,
        file_id: str,
        filename: str,
        success: bool,
        notion_url: str | None = None,
        error: str | None = None
    ) -> None:
        """
        Mark a file as processed.
        
        Args:
            file_id: Google Drive file ID.
            filename: Name of the file.
            success: Whether processing was successful.
            notion_url: URL of created Notion page (if successful).
            error: Error message (if failed).
        """
        record = ProcessedFile(
            file_id=file_id,
            filename=filename,
            processed_at=datetime.utcnow().isoformat(),
            success=success,
            notion_url=notion_url,
            error=error
        )
        
        self._history[file_id] = record
        self._save()
        
        status = "successfully" if success else "with errors"
        print(f"[History] Marked {filename} as processed {status}")
    
    def get_record(self, file_id: str) -> ProcessedFile | None:
        """
        Get the processing record for a file.
        
        Args:
            file_id: Google Drive file ID.
            
        Returns:
            ProcessedFile record, or None if not found.
        """
        return self._history.get(file_id)
    
    def get_stats(self) -> dict[str, int]:
        """
        Get processing statistics.
        
        Returns:
            Dictionary with total, successful, and failed counts.
        """
        total = len(self._history)
        successful = sum(1 for r in self._history.values() if r.success)
        failed = total - successful
        
        return {
            "total": total,
            "successful": successful,
            "failed": failed
        }
    
    def clear(self) -> None:
        """Clear all history (use with caution)."""
        self._history = {}
        self._save()
        print("[History] History cleared")
