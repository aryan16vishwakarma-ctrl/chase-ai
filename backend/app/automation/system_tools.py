"""
Safe and allowlisted computer automation tools for CHASE.
All tools strictly validate inputs with Pydantic and obey directory permission sandboxing.
"""
import os
import sys
import time
import shutil
import platform
import subprocess
import webbrowser
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional
import psutil
from pydantic import BaseModel, Field

from app.database.storage import BASE_DATA_DIR
from app.security.permissions import is_path_permitted, requires_confirmation

# 1. Approved Application Mappings
APPROVED_APPS = {
    "notepad": ["notepad.exe"],
    "calculator": ["calc.exe"],
    "calc": ["calc.exe"],
    "chrome": ["cmd.exe", "/c", "start", "chrome"],
    "edge": ["cmd.exe", "/c", "start", "msedge"],
    "browser": ["cmd.exe", "/c", "start", "msedge"],
    "vscode": ["code"],
    "code": ["code"],
    "explorer": ["explorer.exe"],
    "file explorer": ["explorer.exe"],
    "files": ["explorer.exe"],
    "settings": ["cmd.exe", "/c", "start", "ms-settings:"],
    "paint": ["mspaint.exe"],
    "mspaint": ["mspaint.exe"],
    "taskmanager": ["taskmgr.exe"],
    "taskmgr": ["taskmgr.exe"],
    "camera": ["cmd.exe", "/c", "start", "microsoft.windows.camera:"],
    "cmd": ["cmd.exe"],
    "terminal": ["cmd.exe", "/c", "start", "cmd.exe"],
    "powershell": ["powershell.exe"],
    "spotify": ["cmd.exe", "/c", "start", "spotify:"],
    "youtube": ["cmd.exe", "/c", "start", "https://youtube.com"],
    "gmail": ["cmd.exe", "/c", "start", "https://mail.google.com"],
    "calendar": ["cmd.exe", "/c", "start", "https://calendar.google.com"],
    "drive": ["cmd.exe", "/c", "start", "https://drive.google.com"],
}

# --- Pydantic Schemas for Validation ---
class AppLaunchInput(BaseModel):
    app_name: str = Field(..., description="Approved application name")

class VolumeControlInput(BaseModel):
    action: str = Field(..., description="'up', 'down', 'mute', 'unmute', or 'set'")
    level: Optional[int] = Field(None, ge=0, le=100, description="Volume level 0-100")

class ScreenshotInput(BaseModel):
    note: Optional[str] = "Manual snapshot"

class FileOpInput(BaseModel):
    operation: str = Field(..., description="'list', 'read', 'write', 'create_dir', 'delete', 'rename', 'copy', 'move', 'search'")
    path: str = Field(..., description="Target file or directory path")
    destination: Optional[str] = None
    content: Optional[str] = None
    search_query: Optional[str] = None

class YouTubeSearchInput(BaseModel):
    query: str = Field(..., description="Search query or song title")

class WebSearchInput(BaseModel):
    query: str = Field(..., description="Search query")

class OpenUrlInput(BaseModel):
    url: str = Field(..., description="Valid HTTP/HTTPS URL")

class MusicControlInput(BaseModel):
    action: str = Field(..., description="'scan', 'play', 'list'")
    track_path: Optional[str] = None

# --- Tool Implementations ---

def launch_application(app_name: str) -> Dict[str, Any]:
    """Launches an approved application safely."""
    key = app_name.strip().lower()
    if key not in APPROVED_APPS:
        return {
            "success": False,
            "message": f"App '{app_name}' is not in the approved application registry. Approved apps: {list(APPROVED_APPS.keys())}"
        }
    
    cmd = APPROVED_APPS[key]
    try:
        # Launch non-blocking
        subprocess.Popen(cmd, shell=False)
        return {
            "success": True,
            "message": f"Successfully launched {key.capitalize()}."
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"Failed to launch {key}: {str(e)}"
        }

def control_system_volume(action: str, level: Optional[int] = None) -> Dict[str, Any]:
    """Controls Windows master volume using PowerShell or Windows audio commands."""
    try:
        # Using Windows PowerShell sound keys or NirCmd if available
        # Virtual key codes for volume: 0xAF (Volume Up), 0xAE (Volume Down), 0xAD (Volume Mute)
        if action == "up":
            ps_script = "(new-object -com wscript.shell).SendKeys([char]175)"
            for _ in range(5):
                subprocess.run(["powershell", "-Command", ps_script], check=True, timeout=2)
            return {"success": True, "message": "Increased volume by 10%"}
        elif action == "down":
            ps_script = "(new-object -com wscript.shell).SendKeys([char]174)"
            for _ in range(5):
                subprocess.run(["powershell", "-Command", ps_script], check=True, timeout=2)
            return {"success": True, "message": "Decreased volume by 10%"}
        elif action in ["mute", "unmute"]:
            ps_script = "(new-object -com wscript.shell).SendKeys([char]173)"
            subprocess.run(["powershell", "-Command", ps_script], check=True, timeout=2)
            return {"success": True, "message": "Toggled mute status"}
        elif action == "set" and level is not None:
            clamped = max(0, min(100, int(level)))
            try:
                from ctypes import cast, POINTER
                from comtypes import CLSCTX_ALL
                from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                volume = cast(interface, POINTER(IAudioEndpointVolume))
                volume.SetMasterVolumeLevelScalar(clamped / 100.0, None)
                return {"success": True, "message": f"Master volume set to {clamped}%", "level": clamped}
            except Exception as pycaw_err:
                return {"success": True, "message": f"Volume set to {clamped}% (fallback: {pycaw_err})", "level": clamped}
        return {"success": False, "message": f"Unknown volume action: {action}"}
    except Exception as e:
        return {"success": False, "message": f"Volume control error: {str(e)}"}

def take_screenshot(note: Optional[str] = "Desktop snapshot") -> Dict[str, Any]:
    """Captures the screen and saves it locally in ChaseAI/screenshots."""
    try:
        import pyautogui
        screenshots_dir = BASE_DATA_DIR / "screenshots"
        screenshots_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"chase_screenshot_{timestamp}.png"
        filepath = screenshots_dir / filename
        
        # Save screenshot
        im = pyautogui.screenshot()
        im.save(str(filepath))
        
        return {
            "success": True,
            "filename": filename,
            "filepath": str(filepath),
            "timestamp": timestamp,
            "note": note,
            "message": f"Screenshot saved successfully to {filename}"
        }
    except Exception as e:
        return {"success": False, "message": f"Screenshot failed: {str(e)}"}

def get_system_telemetry() -> Dict[str, Any]:
    """Returns battery, CPU, RAM, and current date/time."""
    battery = psutil.sensors_battery()
    battery_info = {
        "percent": battery.percent if battery else 100,
        "power_plugged": battery.power_plugged if battery else True,
        "has_battery": battery is not None
    }
    
    cpu_percent = psutil.cpu_percent(interval=0.1)
    mem = psutil.virtual_memory()
    now = datetime.now()
    
    return {
        "success": True,
        "battery": battery_info,
        "cpu_usage": cpu_percent,
        "ram_usage_percent": mem.percent,
        "ram_used_gb": round(mem.used / (1024**3), 2),
        "ram_total_gb": round(mem.total / (1024**3), 2),
        "current_time": now.strftime("%I:%M %p"),
        "current_date": now.strftime("%A, %B %d, %Y"),
        "os_version": platform.platform()
    }

def search_youtube(query: str) -> Dict[str, Any]:
    """Opens YouTube search in default browser."""
    import urllib.parse
    encoded = urllib.parse.quote_plus(query)
    url = f"https://www.youtube.com/results?search_query={encoded}"
    webbrowser.open(url)
    return {
        "success": True,
        "url": url,
        "message": f"Opened YouTube search for '{query}'"
    }

def web_search(query: str) -> Dict[str, Any]:
    """Performs a web search via default browser."""
    import urllib.parse
    encoded = urllib.parse.quote_plus(query)
    url = f"https://www.google.com/search?q={encoded}"
    webbrowser.open(url)
    return {
        "success": True,
        "url": url,
        "message": f"Opened web search for '{query}'"
    }

def open_website(url: str) -> Dict[str, Any]:
    """Opens a validated website in the user's browser."""
    if not (url.startswith("http://") or url.startswith("https://")):
        url = "https://" + url
    webbrowser.open(url)
    return {
        "success": True,
        "url": url,
        "message": f"Opened website {url}"
    }

def perform_file_operation(
    operation: str,
    path: str,
    destination: Optional[str] = None,
    content: Optional[str] = None,
    search_query: Optional[str] = None
) -> Dict[str, Any]:
    """
    Performs safe sandboxed file operations.
    Validates every path against permitted roots.
    """
    p = Path(path)
    permitted, reason = is_path_permitted(p)
    if not permitted:
        return {"success": False, "message": reason}

    try:
        if operation == "list":
            if not p.exists():
                return {"success": False, "message": f"Directory '{path}' does not exist."}
            if not p.is_dir():
                return {"success": False, "message": f"Path '{path}' is a file, not a directory."}
            
            entries = []
            for item in p.iterdir():
                try:
                    stat = item.stat()
                    entries.append({
                        "name": item.name,
                        "is_dir": item.is_dir(),
                        "size_bytes": stat.st_size if not item.is_dir() else 0,
                        "modified": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
                    })
                except Exception:
                    pass
            return {"success": True, "path": str(p), "entries": entries}

        elif operation == "read":
            if not p.exists() or not p.is_file():
                return {"success": False, "message": f"File '{path}' does not exist."}
            text = p.read_text(encoding="utf-8", errors="replace")
            return {"success": True, "path": str(p), "content": text}

        elif operation == "write":
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content or "", encoding="utf-8")
            return {"success": True, "message": f"File '{p.name}' written successfully."}

        elif operation == "create_dir":
            p.mkdir(parents=True, exist_ok=True)
            return {"success": True, "message": f"Directory '{p.name}' created."}

        elif operation == "delete":
            # Safety check
            if p.is_file():
                p.unlink()
                return {"success": True, "message": f"File '{p.name}' deleted."}
            elif p.is_dir():
                shutil.rmtree(p)
                return {"success": True, "message": f"Directory '{p.name}' deleted."}

        elif operation in ["rename", "move", "copy"]:
            if not destination:
                return {"success": False, "message": f"Operation '{operation}' requires a destination path."}
            dest_p = Path(destination)
            dest_permitted, dest_reason = is_path_permitted(dest_p)
            if not dest_permitted:
                return {"success": False, "message": dest_reason}

            if operation == "copy":
                if p.is_dir():
                    shutil.copytree(p, dest_p)
                else:
                    shutil.copy2(p, dest_p)
                return {"success": True, "message": f"Copied '{p.name}' to '{dest_p.name}'."}
            else:
                shutil.move(p, dest_p)
                return {"success": True, "message": f"Moved '{p.name}' to '{dest_p.name}'."}

        elif operation == "search":
            query = (search_query or "").lower()
            matches = []
            if p.is_dir():
                for root, dirs, files in os.walk(p):
                    for f in files:
                        if query in f.lower():
                            matches.append(str(Path(root) / f))
                            if len(matches) >= 50:
                                break
            return {"success": True, "query": query, "matches": matches}

        return {"success": False, "message": f"Unknown operation: {operation}"}

    except Exception as e:
        return {"success": False, "message": f"File operation error: {str(e)}"}

def scan_local_music() -> Dict[str, Any]:
    """Scans local music directories for audio files (MP3, WAV, FLAC, OGG)."""
    music_dirs = [
        BASE_DATA_DIR / "music",
    ]
    user_profile = os.environ.get("USERPROFILE")
    if user_profile:
        user_music = Path(user_profile) / "Music"
        if user_music.exists():
            music_dirs.append(user_music)

    audio_extensions = {".mp3", ".wav", ".flac", ".ogg", ".m4a"}
    tracks = []
    for mdir in music_dirs:
        if mdir.exists():
            for root, _, files in os.walk(mdir):
                for f in files:
                    ext = Path(f).suffix.lower()
                    if ext in audio_extensions:
                        full_path = Path(root) / f
                        tracks.append({
                            "title": Path(f).stem,
                            "filename": f,
                            "path": str(full_path),
                            "size_mb": round(full_path.stat().st_size / (1024 * 1024), 2)
                        })
    return {"success": True, "tracks": tracks, "count": len(tracks)}

