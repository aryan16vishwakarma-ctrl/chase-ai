"""
Security and Directory Permission Management for CHASE AI.
Guarantees tool execution safety and sandboxing inside approved directories.
"""
import os
from pathlib import Path
from typing import List, Tuple
from app.database.storage import BASE_DATA_DIR

# Dangerous shell commands or system operations that must NEVER be executed
RESTRICTED_COMMAND_PATTERNS = [
    "format ", "del /s", "rmdir /s", "rm -rf", "drop table", "reg delete",
    "shutdown", "restart-computer", "stop-computer"
]

def get_permitted_roots() -> List[Path]:
    """Returns list of allowed directory roots that CHASE can read/write."""
    roots = [
        BASE_DATA_DIR.resolve(),
    ]
    # Allow user's Documents and Downloads if accessible
    user_profile = os.environ.get("USERPROFILE")
    if user_profile:
        p = Path(user_profile)
        for sub in ["Documents", "Downloads", "Music", "Pictures"]:
            folder = p / sub
            if folder.exists():
                roots.append(folder.resolve())
    return roots

def is_path_permitted(target_path: str | Path, allow_create_parent: bool = False) -> Tuple[bool, str]:
    """
    Checks if target_path is within one of the approved roots.
    Prevents path traversal attacks (e.g., ../../Windows/System32).
    """
    try:
        resolved = Path(target_path).resolve()
        permitted = get_permitted_roots()
        
        for root in permitted:
            try:
                # If target is within root
                resolved.relative_to(root)
                return True, "Path permitted."
            except ValueError:
                continue
                
        # If not inside standard permitted roots, check if it's within current workspace
        workspace = Path(__file__).resolve().parents[3]
        try:
            resolved.relative_to(workspace)
            return True, "Workspace path permitted."
        except ValueError:
            pass

        return False, f"Access denied: Path '{resolved}' is outside permitted directories."
    except Exception as e:
        return False, f"Path validation error: {str(e)}"

def requires_confirmation(tool_name: str, args: dict) -> Tuple[bool, str]:
    """
    Identifies high-impact or destructive operations that require explicit user confirmation.
    """
    if tool_name in ["delete_file", "delete_folder"]:
        return True, f"Permanently delete {args.get('path')}?"
    if tool_name in ["organize_folder"]:
        return True, f"Move and reorganize all files in {args.get('folder_path')}?"
    if tool_name in ["system_shutdown", "system_restart"]:
        return True, "Shut down or restart the computer?"
    return False, ""

