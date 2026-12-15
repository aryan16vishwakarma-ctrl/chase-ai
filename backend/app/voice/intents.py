"""
Deterministic Local Intent Router for CHASE Voice Engine 2.0.
Routes voice commands using text normalization, regex, aliases, and keyword matching.
Works 100% offline without Ollama or internet.
Distinguishes local commands from online commands cleanly.
"""
import re
import socket
import json
from datetime import datetime
from typing import Dict, Any, Optional, Tuple

from app.automation.system_tools import (
    APPROVED_APPS,
    launch_application,
    control_system_volume,
    take_screenshot,
    perform_file_operation,
    scan_local_music,
    search_youtube,
    web_search,
)
from app.database.session import SessionLocal
from app.database.models import Setting, ActivityLog


WORD_TO_NUM = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
    "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
    "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
    "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90, "hundred": 100,
}

APP_ALIASES = {
    "chrome": "chrome",
    "google chrome": "chrome",
    "edge": "edge",
    "microsoft edge": "edge",
    "browser": "browser",
    "vs code": "vscode",
    "vscode": "vscode",
    "visual studio code": "vscode",
    "code": "vscode",
    "calculator": "calculator",
    "calc": "calculator",
    "notepad": "notepad",
    "file explorer": "explorer",
    "explorer": "explorer",
    "files": "explorer",
    "settings": "settings",
    "paint": "paint",
    "ms paint": "paint",
    "task manager": "taskmanager",
    "camera": "camera",
    "terminal": "terminal",
    "cmd": "cmd",
    "command prompt": "cmd",
    "powershell": "powershell",
}


def check_internet_available(timeout: float = 1.5) -> bool:
    try:
        socket.create_connection(("8.8.8.8", 53), timeout=timeout).close()
        return True
    except OSError:
        return False


def normalize_text(text: str) -> str:
    t = (text or "").strip().lower()
    # Strip wake phrases if user spoke them inline
    t = re.sub(r"^(?:hey|ok|okay|hi|hello)\s+(?:chase|goku)\s*[,!.:;]?\s*", "", t)
    t = re.sub(r"\s+", " ", t)
    return t.strip()


def _extract_number(text: str) -> Optional[int]:
    m = re.search(r"\b(\d{1,3})\b", text)
    if m:
        return int(m.group(1))
    total = 0
    found = False
    for tok in re.findall(r"[a-z]+", text):
        if tok in WORD_TO_NUM:
            total += WORD_TO_NUM[tok]
            found = True
    return total if found else None


def _extract_alarm_time(text: str) -> Optional[str]:
    # Numeric: "at 7 am", "at 6:30", "at 7:30 pm"
    m = re.search(r"\b(\d{1,2})(?::(\d{2}))?\s*(am|pm|a\.m\.|p\.m\.)?\b", text)
    if m:
        hour = int(m.group(1))
        minute = int(m.group(2) or 0)
        ampm = (m.group(3) or "").replace(".", "")
        if ampm == "pm" and hour < 12:
            hour += 12
        elif ampm == "am" and hour == 12:
            hour = 0
        if 0 <= hour <= 23 and 0 <= minute <= 59:
            return f"{hour:02d}:{minute:02d}"

    # Worded: "seven am", "six thirty"
    tokens = re.findall(r"[a-z]+", text)
    hour = None
    minute = 0
    ampm = ""
    for tok in tokens:
        if tok in ("am", "pm"):
            ampm = tok
        elif tok in WORD_TO_NUM:
            val = WORD_TO_NUM[tok]
            if hour is None and 1 <= val <= 12:
                hour = val
            elif hour is not None and 0 <= val <= 59:
                minute = val
    if hour is not None:
        if ampm == "pm" and hour < 12:
            hour += 12
        elif ampm == "am" and hour == 12:
            hour = 0
        return f"{hour:02d}:{minute:02d}"
    return None


def _save_local_alarm(time_24: str, label: str = "Morning Wake-Up") -> Dict[str, Any]:
    db = SessionLocal()
    try:
        rec = db.query(Setting).filter_by(key="chase_alarms").first()
        alarms = json.loads(rec.value_json) if rec else []
        new_alarm = {
            "id": f"alarm_{int(datetime.now().timestamp())}",
            "time": time_24,
            "label": label,
            "enabled": True,
            "schedule": "daily",
            "created_at": datetime.now().isoformat(),
        }
        alarms.append(new_alarm)
        if rec:
            rec.value_json = json.dumps(alarms)
        else:
            db.add(Setting(key="chase_alarms", value_json=json.dumps(alarms)))
        db.commit()
        return {"success": True, "alarm": new_alarm, "count": len(alarms)}
    finally:
        db.close()


def _get_local_alarms() -> list:
    db = SessionLocal()
    try:
        rec = db.query(Setting).filter_by(key="chase_alarms").first()
        return json.loads(rec.value_json) if rec else []
    finally:
        db.close()


def _log_activity(action_type: str, description: str, status: str = "success"):
    db = SessionLocal()
    try:
        db.add(ActivityLog(action_type=action_type, description=description, status=status))
        db.commit()
    except Exception:
        pass
    finally:
        db.close()


def parse_intent(raw_text: str) -> Dict[str, Any]:
    """Deterministically parse raw recognized text into an intent payload."""
    text = normalize_text(raw_text)
    if not text:
        return {"intent": "empty", "requires_internet": False, "params": {}}

    # 1. Open applications (local)
    m_open = re.match(r"^(?:open|launch|start|run)\s+(.+)$", text)
    if m_open:
        target = m_open.group(1).strip()
        # Online app shortcuts
        if target in ("gmail", "mail", "email"):
            return {"intent": "open_online_app", "requires_internet": True, "params": {"app": "gmail"}}
        if target in ("youtube",):
            return {"intent": "open_online_app", "requires_internet": True, "params": {"app": "youtube"}}
        if target in ("spotify",):
            return {"intent": "open_online_app", "requires_internet": True, "params": {"app": "spotify"}}
        if target in ("calendar", "google calendar"):
            return {"intent": "open_online_app", "requires_internet": True, "params": {"app": "calendar"}}

        # UI Pages
        page_map = {
            "invoice": "invoices",
            "invoices": "invoices",
            "invoice manager": "invoices",
            "company": "company",
            "crm": "company",
            "company crm": "company",
            "documents": "documents",
            "document assistant": "documents",
            "automation": "automation",
            "character studio": "studio",
            "studio": "studio",
            "dashboard": "dashboard",
            "home": "dashboard",
            "memory": "memory",
            "history": "history",
            "chat history": "history",
            "voice engine": "voice",
        }
        if target in page_map:
            return {"intent": "navigate_page", "requires_internet": False, "params": {"page": page_map[target]}}

        # Local apps
        for alias, canonical in APP_ALIASES.items():
            if alias == target or alias in target:
                return {"intent": "open_app", "requires_internet": False, "params": {"app_name": canonical}}

    # 2. Volume control (local)
    if any(k in text for k in ("increase volume", "volume up", "louder", "raise volume", "turn up volume")):
        return {"intent": "volume_control", "requires_internet": False, "params": {"action": "up"}}
    if any(k in text for k in ("decrease volume", "volume down", "quieter", "lower volume", "turn down volume")):
        return {"intent": "volume_control", "requires_internet": False, "params": {"action": "down"}}
    if "unmute" in text:
        return {"intent": "volume_control", "requires_internet": False, "params": {"action": "unmute"}}
    if "mute" in text:
        return {"intent": "volume_control", "requires_internet": False, "params": {"action": "mute"}}
    if "volume" in text and ("set" in text or "to" in text or "%" in text or "percent" in text):
        lvl = _extract_number(text)
        if lvl is not None:
            return {"intent": "volume_control", "requires_internet": False, "params": {"action": "set", "level": max(0, min(100, lvl))}}

    # 3. File search (local)
    m_find = re.search(r"(?:find|search|locate)\s+(?:my\s+)?(.+?)(?:\s+files?)?$", text)
    if m_find and ("file" in text or "folder" in text or "project" in text or "document" in text):
        query = m_find.group(1).replace("files", "").replace("file", "").strip()
        return {"intent": "search_files", "requires_internet": False, "params": {"query": query or "project"}}

    # 4. Screenshot (local)
    if "screenshot" in text or "take a picture of screen" in text or "capture screen" in text:
        return {"intent": "take_screenshot", "requires_internet": False, "params": {}}

    # 5. Local music (local)
    if "local music" in text or ("play" in text and "local" in text):
        return {"intent": "play_local_music", "requires_internet": False, "params": {}}

    # 6. Business / Invoice workflow (local)
    if any(k in text for k in ("create an invoice", "create invoice", "new invoice", "start invoice", "generate invoice")):
        return {"intent": "start_invoice_workflow", "requires_internet": False, "params": {"page": "invoices"}}
    if "quotation" in text:
        return {"intent": "navigate_page", "requires_internet": False, "params": {"page": "invoices"}}

    # 7. Alarms (local SQLite)
    if any(k in text for k in ("wake me up", "set alarm", "set my daily", "morning alarm", "create alarm")):
        t24 = _extract_alarm_time(text) or "07:00"
        return {"intent": "create_alarm", "requires_internet": False, "params": {"time": t24}}
    if "next alarm" in text or "what's my alarm" in text or "list alarm" in text:
        return {"intent": "get_next_alarm", "requires_internet": False, "params": {}}
    if any(k in text for k in ("disable alarm", "cancel alarm", "turn off alarm", "stop alarm")):
        return {"intent": "disable_alarm", "requires_internet": False, "params": {}}

    # 8. Character movement & animations (local)
    if any(k in text for k in ("go left", "walk left", "move left")):
        return {"intent": "character_move", "requires_internet": False, "params": {"direction": "left", "state": "walking"}}
    if any(k in text for k in ("go right", "walk right", "move right")):
        return {"intent": "character_move", "requires_internet": False, "params": {"direction": "right", "state": "walking"}}
    if any(k in text for k in ("start walking", "walk around", "roam")):
        return {"intent": "character_state", "requires_internet": False, "params": {"state": "walking", "roaming": True}}
    if any(k in text for k in ("stop walking", "stop moving", "stand still", "idle")):
        return {"intent": "character_state", "requires_internet": False, "params": {"state": "idle", "roaming": False}}
    if "run" in text or "sprint" in text:
        return {"intent": "character_state", "requires_internet": False, "params": {"state": "running", "roaming": True}}
    if "jump" in text:
        return {"intent": "character_state", "requires_internet": False, "params": {"state": "jumping"}}
    if "sit" in text:
        return {"intent": "character_state", "requires_internet": False, "params": {"state": "sitting", "roaming": False}}
    if "sleep" in text:
        return {"intent": "character_state", "requires_internet": False, "params": {"state": "sleeping", "roaming": False}}
    if "follow cursor" in text or "follow mouse" in text:
        return {"intent": "character_behavior", "requires_internet": False, "params": {"followCursor": True}}

    # 9. Online commands (require internet)
    if "youtube" in text:
        q = re.sub(r".*youtube\s*(?:for|search)?", "", text).strip()
        return {"intent": "search_youtube", "requires_internet": True, "params": {"query": q or "minecraft"}}
    if "spotify" in text or ("play " in text and "local" not in text):
        return {"intent": "open_online_app", "requires_internet": True, "params": {"app": "spotify", "query": text}}
    if "email" in text or "gmail" in text:
        return {"intent": "open_online_app", "requires_internet": True, "params": {"app": "gmail"}}

    # 10. Simple conversational greetings (local)
    if text in ("hello", "hi", "hey", "hey chase", "good morning", "good evening", "how are you", "who are you"):
        return {"intent": "greeting", "requires_internet": False, "params": {"text": text}}

    return {"intent": "unknown", "requires_internet": False, "params": {"raw": raw_text}}


def execute_intent(raw_text: str, dry_run: bool = False) -> Dict[str, Any]:
    """Parse and execute a recognized voice command locally."""
    parsed = parse_intent(raw_text)
    intent = parsed["intent"]
    params = parsed["params"]
    requires_net = parsed["requires_internet"]

    if dry_run:
        return {
            "success": intent != "unknown",
            "intent": intent,
            "params": params,
            "requires_internet": requires_net,
            "response": f"Matched intent '{intent}' with params {params}",
        }

    if requires_net and not check_internet_available():
        return {
            "success": False,
            "intent": intent,
            "requires_internet": True,
            "offline_blocked": True,
            "response": "Internet is currently unavailable, so I cannot complete this online action. Local commands like opening apps, volume, files, and alarms still work offline.",
        }

    if intent == "empty":
        return {"success": False, "intent": intent, "response": "I didn't catch anything. Please try speaking again."}

    if intent == "open_app":
        app_name = params["app_name"]
        res = launch_application(app_name)
        _log_activity("voice_open_app", f"Opened {app_name}", "success" if res.get("success") else "error")
        return {
            "success": bool(res.get("success")),
            "intent": intent,
            "params": params,
            "response": f"Opening {app_name.capitalize()}." if res.get("success") else res.get("message", "Could not open app."),
            "character_state": "interacting" if res.get("success") else "error",
        }

    if intent == "volume_control":
        res = control_system_volume(params["action"], params.get("level"))
        _log_activity("voice_volume", res.get("message", "Volume"), "success" if res.get("success") else "error")
        return {
            "success": bool(res.get("success")),
            "intent": intent,
            "params": params,
            "response": res.get("message", "Volume updated."),
            "character_state": "happy" if res.get("success") else "error",
        }

    if intent == "search_files":
        from pathlib import Path
        home_dir = str(Path.home())
        res = perform_file_operation("search", path=home_dir, search_query=params["query"])
        matches = res.get("results", []) if isinstance(res, dict) else []
        count = len(matches)
        return {
            "success": True,
            "intent": intent,
            "params": params,
            "results": matches[:10],
            "navigate": "files",
            "response": f"Found {count} matching items for {params['query']}." if count else f"Searched your folders for {params['query']}. Opening File Explorer.",
            "character_state": "happy",
        }

    if intent == "take_screenshot":
        res = take_screenshot("Voice command snapshot")
        return {
            "success": bool(res.get("success")),
            "intent": intent,
            "response": "Screenshot saved locally!" if res.get("success") else res.get("message", "Screenshot failed."),
            "character_state": "happy",
        }

    if intent == "play_local_music":
        res = scan_local_music()
        tracks = res.get("tracks", []) if isinstance(res, dict) else []
        return {
            "success": True,
            "intent": intent,
            "tracks": tracks[:10],
            "response": f"Found {len(tracks)} local audio tracks in your Music folder." if tracks else "No local audio files found in your Music folder.",
            "character_state": "happy",
        }

    if intent in ("navigate_page", "start_invoice_workflow"):
        page = params["page"]
        return {
            "success": True,
            "intent": intent,
            "navigate": page,
            "response": f"Opening {page.replace('-', ' ')} for you.",
            "character_state": "interacting",
        }

    if intent == "create_alarm":
        saved = _save_local_alarm(params["time"])
        return {
            "success": True,
            "intent": intent,
            "alarm": saved["alarm"],
            "response": f"Alarm set for {params['time']}!",
            "character_state": "happy",
        }

    if intent == "get_next_alarm":
        alarms = [a for a in _get_local_alarms() if a.get("enabled")]
        if not alarms:
            return {"success": True, "intent": intent, "response": "You have no active alarms set.", "character_state": "idle"}
        next_a = alarms[0]
        return {"success": True, "intent": intent, "alarm": next_a, "response": f"Your next alarm is set for {next_a['time']}.", "character_state": "talking"}

    if intent == "disable_alarm":
        db = SessionLocal()
        try:
            rec = db.query(Setting).filter_by(key="chase_alarms").first()
            if rec:
                alarms = json.loads(rec.value_json)
                for a in alarms:
                    a["enabled"] = False
                rec.value_json = json.dumps(alarms)
                db.commit()
        finally:
            db.close()
        return {"success": True, "intent": intent, "response": "Disabled your scheduled alarms.", "character_state": "idle"}

    if intent in ("character_move", "character_state", "character_behavior"):
        return {
            "success": True,
            "intent": intent,
            "params": params,
            "character_action": params,
            "character_state": params.get("state", "walking"),
            "response": f"Okay! {raw_text}.",
        }

    if intent == "open_online_app":
        app_key = params["app"]
        res = launch_application(app_key)
        return {
            "success": bool(res.get("success")),
            "intent": intent,
            "requires_internet": True,
            "response": f"Opening {app_key.capitalize()}." if res.get("success") else res.get("message", "Could not open app."),
            "character_state": "interacting",
        }

    if intent == "search_youtube":
        res = search_youtube(params["query"])
        return {
            "success": bool(res.get("success")),
            "intent": intent,
            "requires_internet": True,
            "response": f"Searching YouTube for {params['query']}.",
            "character_state": "interacting",
        }

    if intent == "greeting":
        return {
            "success": True,
            "intent": intent,
            "response": "Hey! I'm CHASE, running 100% offline and ready for your commands.",
            "character_state": "happy",
        }

    # Unknown command -> clear clarification prompt
    return {
        "success": False,
        "intent": "unknown",
        "response": f"I heard '{raw_text}', but I'm not sure which action to run. Try saying 'Open Chrome', 'Open Calculator', 'Set volume to 50 percent', or 'Start walking'.",
        "character_state": "confused",
    }
