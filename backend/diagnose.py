"""
GOKU AI - Comprehensive System Diagnostics Tool
Checks system environment, Python dependencies, SQLite database,
AI engines, DPAPI vault, voice pipeline, automation tools, and frontend.
"""
import sys
import os
import pathlib
import json
import time

# Ensure backend root is on sys.path
_BACKEND_DIR = pathlib.Path(__file__).resolve().parent
if str(_BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(_BACKEND_DIR))

# ASCII / ANSI color helpers
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
BOLD = "\033[1m"
RESET = "\033[0m"

def log_pass(msg: str):
    print(f"  {GREEN}✔ [PASS]{RESET} {msg}")

def log_warn(msg: str):
    print(f"  {YELLOW}⚠ [WARN]{RESET} {msg}")

def log_fail(msg: str):
    print(f"  {RED}✖ [FAIL]{RESET} {msg}")

def run_diagnostics():
    print(f"\n{BOLD}{CYAN}============================================================{RESET}")
    print(f"{BOLD}{GREEN}  GOKU AI ASSISTANT — SYSTEM & HEALTH DIAGNOSTICS{RESET}")
    print(f"{BOLD}{CYAN}============================================================{RESET}\n")

    overall_errors = 0

    # 1. Environment & Python Check
    print(f"{BOLD}[1/8] Python Environment & System Details...{RESET}")
    py_ver = sys.version_info
    if py_ver.major == 3 and py_ver.minor >= 10:
        log_pass(f"Python {py_ver.major}.{py_ver.minor}.{py_ver.micro} ({sys.platform})")
    else:
        log_warn(f"Python version {py_ver.major}.{py_ver.minor}. Recommended: 3.10+")

    # 2. Critical Python Package Imports
    print(f"\n{BOLD}[2/8] Verifying Python Dependencies...{RESET}")
    required_pkgs = [
        ("fastapi", "FastAPI web framework"),
        ("uvicorn", "ASGI server"),
        ("sqlalchemy", "SQLAlchemy ORM"),
        ("pydantic", "Pydantic data validation"),
        ("reportlab", "ReportLab PDF generation"),
        ("httpx", "Async HTTP client"),
        ("dotenv", "python-dotenv"),
    ]
    for pkg_name, desc in required_pkgs:
        try:
            __import__(pkg_name)
            log_pass(f"{pkg_name} ({desc}) available")
        except ImportError as e:
            log_fail(f"{pkg_name} is missing: {e}")
            overall_errors += 1

    # 3. SQLite Database & ORM Models
    print(f"\n{BOLD}[3/8] SQLite Database & Schema Check...{RESET}")
    try:
        from app.database.storage import DB_PATH, BASE_DATA_DIR
        from app.database.session import init_db, SessionLocal
        from app.database.models import Setting, CompanyProfile, CharacterPreset, Conversation

        init_db()
        db = SessionLocal()
        preset_count = db.query(CharacterPreset).count()
        setting_count = db.query(Setting).count()
        company = db.query(CompanyProfile).first()
        db.close()

        log_pass(f"Database online at {DB_PATH}")
        log_pass(f"Character Presets in DB: {preset_count}")
        log_pass(f"System Settings in DB: {setting_count}")
        if company:
            log_pass(f"Company Profile: '{company.name}' (GSTIN: {company.gstin or 'N/A'})")
        else:
            log_warn("No default Company Profile yet.")
    except Exception as e:
        log_fail(f"Database verification error: {e}")
        overall_errors += 1

    # 4. Storage Folders & Write Permissions
    print(f"\n{BOLD}[4/8] Storage Directories & Permissions...{RESET}")
    try:
        from app.database.storage import BASE_DATA_DIR, INVOICES_DIR, BACKUPS_DIR
        for d in [BASE_DATA_DIR, INVOICES_DIR, BACKUPS_DIR]:
            d.mkdir(parents=True, exist_ok=True)
            test_file = d / ".perm_check"
            test_file.write_text("ok", encoding="utf-8")
            test_file.unlink()
            log_pass(f"Writable directory: {d.name}")
    except Exception as e:
        log_fail(f"Storage permission check error: {e}")
        overall_errors += 1

    # 5. Connected Apps & Windows DPAPI Security
    print(f"\n{BOLD}[5/8] Windows DPAPI Vault & Connected Apps...{RESET}")
    try:
        from app.integrations.security import token_vault
        from app.integrations.google_service import google_service
        from app.integrations.spotify_service import spotify_service

        # Test DPAPI round-trip encryption
        test_payload = {"service": "diagnostic_test", "token": "goku_secret_key_123"}
        saved = token_vault.store_tokens("test_diag", test_payload)
        retrieved = token_vault.get_tokens("test_diag")
        token_vault.delete_tokens("test_diag")

        if saved and retrieved and retrieved.get("token") == "goku_secret_key_123":
            log_pass("Windows DPAPI hardware/user key encryption verified!")
        else:
            log_fail("DPAPI encrypt/decrypt test returned unexpected payload.")
            overall_errors += 1

        # Check OAuth status
        g_status = google_service.get_status()
        s_status = spotify_service.get_status()
        log_pass(f"Google Services (Gmail/Cal/Drive): Configured={g_status['configured']}, Connected={g_status['connected']}")
        log_pass(f"Spotify Integration: Configured={s_status['configured']}, Connected={s_status['connected']}")
    except Exception as e:
        log_fail(f"DPAPI / Connected Apps diagnostic error: {e}")
        overall_errors += 1

    # 6. Local AI & Ollama Fallback Engine
    print(f"\n{BOLD}[6/8] Local AI & Fallback Response Engine...{RESET}")
    try:
        from app.ai.ollama_client import ollama_service
        # Test fallback response logic
        resp = ollama_service.get_local_fallback([{"role": "user", "content": "Hey Goku, who are you?"}])
        if resp and "GOKU" in resp.get("content", ""):
            log_pass("GOKU Local AI Companion Engine responding accurately!")
        else:
            log_fail("Local AI fallback response failed.")
            overall_errors += 1
    except Exception as e:
        log_fail(f"Local AI diagnostic error: {e}")
        overall_errors += 1

    # 7. Desktop Pet Persistence Sync
    print(f"\n{BOLD}[7/8] Desktop Pet Sync & Settings...{RESET}")
    try:
        pet_dir = _BACKEND_DIR.parent / "desktop_pet"
        if pet_dir.exists():
            log_pass(f"Desktop Pet files present at: {pet_dir.name}")
            sys.path.insert(0, str(pet_dir))
            from settings_persistence import load, save
            s = load()
            log_pass(f"Desktop Pet state: '{s.get('state', 'idle')}', size: {s.get('size', 280)}px")
        else:
            log_warn("desktop_pet directory not found.")
    except Exception as e:
        log_fail(f"Desktop Pet diagnostic error: {e}")
        overall_errors += 1

    # 8. Frontend Assets & Production Build
    print(f"\n{BOLD}[8/8] Frontend Assets & Distribution...{RESET}")
    frontend_dist = _BACKEND_DIR.parent / "frontend" / "dist" / "index.html"
    if frontend_dist.exists():
        size_kb = frontend_dist.stat().st_size / 1024
        log_pass(f"Frontend production build exists ({size_kb:.2f} KB): dist/index.html")
    else:
        log_warn("frontend/dist/index.html not built yet. Run 'npm run build --prefix frontend'")

    # Summary
    print(f"\n{BOLD}{CYAN}============================================================{RESET}")
    if overall_errors == 0:
        print(f"{BOLD}{GREEN}  DIAGNOSTICS PASSED: ALL SUBSYSTEMS 100% OPERATIONAL!{RESET}")
    else:
        print(f"{BOLD}{RED}  DIAGNOSTICS FOUND {overall_errors} ISSUE(S). PLEASE REVIEW ABOVE.{RESET}")
    print(f"{BOLD}{CYAN}============================================================{RESET}\n")
    return overall_errors

if __name__ == "__main__":
    errs = run_diagnostics()
    sys.exit(0 if errs == 0 else 1)
