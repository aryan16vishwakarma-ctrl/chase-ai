"""
Local storage and directory structure management for CHASE AI.
Default: %LOCALAPPDATA%\\ChaseAI\\ with workspace fallback if sandbox/permission restricted.
"""
import os
import sys
from pathlib import Path

def get_base_data_dir() -> Path:
    """Returns the base data storage directory, allowing env override CHASE_DATA_DIR."""
    override = os.environ.get("CHASE_DATA_DIR")
    if override:
        base = Path(override)
    else:
        local_app_data = os.environ.get("LOCALAPPDATA")
        preferred = Path(local_app_data) / "ChaseAI" if local_app_data else None
        
        # Test if preferred directory is writable
        base = None
        if preferred:
            try:
                preferred.mkdir(parents=True, exist_ok=True)
                test_file = preferred / ".perm_check"
                test_file.write_text("ok")
                test_file.unlink()
                base = preferred
            except (PermissionError, OSError):
                base = None
        
        if base is None:
            # Fallback to local workspace data folder
            # backend/app/database -> parents[2] is backend, parents[3] is project root
            project_root = Path(__file__).resolve().parents[3]
            base = project_root / "data" / "ChaseAI"

    dirs = [
        base / "database",
        base / "memory" / "conversations",
        base / "company" / "invoices",
        base / "company" / "customers",
        base / "company" / "receipts",
        base / "company" / "reports",
        base / "character" / "presets",
        base / "character" / "customizations",
        base / "models" / "language",
        base / "models" / "speech",
        base / "models" / "voices",
        base / "documents" / "indexed",
        base / "backups",
        base / "logs",
        base / "screenshots",
    ]
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)
    
    return base

BASE_DATA_DIR = get_base_data_dir()
DB_PATH = BASE_DATA_DIR / "database" / "chase.db"
DATABASE_URL = f"sqlite:///{DB_PATH}"

INVOICES_DIR = BASE_DATA_DIR / "company" / "invoices"
BACKUPS_DIR = BASE_DATA_DIR / "backups"
DOCUMENTS_DIR = BASE_DATA_DIR / "documents" / "indexed"
