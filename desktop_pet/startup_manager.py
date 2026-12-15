"""
CHASE Desktop Pet - Startup Manager
Add/remove CHASE from Windows startup via the registry.
"""
import winreg
import sys
import pathlib

APP_NAME = "CHASE_DesktopPet"


def _get_launch_command() -> str:
    python = sys.executable
    main_script = str(pathlib.Path(__file__).parent / "main.py")
    return f'"{python}" "{main_script}"'


def add_to_startup() -> bool:
    """Add CHASE to Windows startup for the current user."""
    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            0,
            winreg.KEY_SET_VALUE,
        )
        winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, _get_launch_command())
        winreg.CloseKey(key)
        print(f"[Startup] Added to startup: {_get_launch_command()}")
        return True
    except Exception as e:
        print(f"[Startup] Failed to add to startup: {e}")
        return False


def remove_from_startup() -> bool:
    """Remove CHASE from Windows startup."""
    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            0,
            winreg.KEY_SET_VALUE,
        )
        try:
            winreg.DeleteValue(key, APP_NAME)
        except FileNotFoundError:
            pass
        winreg.CloseKey(key)
        print("[Startup] Removed from startup")
        return True
    except Exception as e:
        print(f"[Startup] Failed to remove from startup: {e}")
        return False


def is_in_startup() -> bool:
    """Check if CHASE is currently set to start with Windows."""
    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            0,
            winreg.KEY_READ,
        )
        try:
            winreg.QueryValueEx(key, APP_NAME)
            winreg.CloseKey(key)
            return True
        except FileNotFoundError:
            winreg.CloseKey(key)
            return False
    except Exception:
        return False

