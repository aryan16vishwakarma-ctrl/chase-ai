"""
CHASE Desktop Pet - Settings Persistence
Saves/loads pet window position, appearance, and state to JSON.
"""
import json
import os
import pathlib
from typing import Any, Dict

# Data directory — try LocalAppData first, fall back to workspace
def _resolve_base() -> pathlib.Path:
    local_appdata = os.environ.get("LOCALAPPDATA", "")
    if local_appdata:
        candidate = pathlib.Path(local_appdata) / "ChaseAI"
        try:
            (candidate / "database").mkdir(parents=True, exist_ok=True)
            test = candidate / "database" / ".perm_test"
            test.write_text("ok")
            test.unlink()
            return candidate
        except Exception:
            pass
    return pathlib.Path(__file__).parent.parent / "data" / "ChaseAI"

_BASE = _resolve_base()
_SETTINGS_PATH = _BASE / "database" / "pet_settings.json"

DEFAULT_SETTINGS: Dict[str, Any] = {
    "x": 100,
    "y": 100,
    "size": 280,
    "speed": 2.0,
    "state": "idle",
    "character_config": {
        "skinTone": "#ffcd94",
        "eyeColor": "#1e293b",
        "hairColor": "#171717",
        "hairStyle": "classic_spiky",
        "transformation": "base",
        "shirtColor": "#ea580c",
        "pantsColor": "#ea580c",
        "undershirtColor": "#1e3a8a",
        "sashColor": "#1e3a8a",
        "wristbandColor": "#1e3a8a",
        "shoesColor": "#1e3a8a",
        "characterSize": 1.0,
        "glowColor": "#facc15",
        "auraColor": "",
        "particlesEnabled": True,
    },
    "favourite_x": 100,
    "favourite_y": 100,
    "start_with_windows": False,
    "click_through_enabled": True,
    "always_on_top": True,
    "show_speech_bubbles": True,
    "movement_enabled": True,
    "movement_interval": 15,
    "backend_url": "http://127.0.0.1:8000",
    "wake_phrase": "hey chase",
    "conversation_id": None,
}


def load() -> Dict[str, Any]:
    """Load settings from disk, merging with defaults."""
    _SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    if _SETTINGS_PATH.exists():
        try:
            with open(_SETTINGS_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            # Merge missing keys from defaults
            merged = dict(DEFAULT_SETTINGS)
            merged.update(data)
            # Deep merge character_config
            if "character_config" in data:
                cfg = dict(DEFAULT_SETTINGS["character_config"])
                cfg.update(data["character_config"])
                merged["character_config"] = cfg
            return merged
        except Exception as e:
            print(f"[Settings] Load error: {e} — using defaults")
    return dict(DEFAULT_SETTINGS)


def save(settings: Dict[str, Any]) -> None:
    """Save settings to disk."""
    _SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(_SETTINGS_PATH, "w", encoding="utf-8") as f:
            json.dump(settings, f, indent=2)
    except Exception as e:
        print(f"[Settings] Save error: {e}")


def update(key: str, value: Any) -> Dict[str, Any]:
    """Load, update one key, save, and return new settings."""
    s = load()
    s[key] = value
    save(s)
    return s


def update_position(x: int, y: int) -> None:
    s = load()
    s["x"] = x
    s["y"] = y
    save(s)


def update_config(config: Dict[str, Any]) -> None:
    s = load()
    if "character_config" not in s:
        s["character_config"] = {}
    s["character_config"].update(config)
    save(s)
