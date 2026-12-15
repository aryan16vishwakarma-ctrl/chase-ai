"""
CHASE Desktop Pet - Main Entry Point
Starts the FastAPI backend, creates the pet window, runs the companion.
"""
import sys
import os
import pathlib
import subprocess
import threading
import time
import signal

# Add parent dir so backend imports work
ROOT = pathlib.Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(pathlib.Path(__file__).parent))

# ===== Imports =====
from settings_persistence import load as load_settings, save as save_settings
from pet_window import PetWindow
from movement_controller import MovementController
from mouse_tracker import MouseTracker
from chat_panel import ChatPanel
from tray_icon import TrayIcon

PYTHON = sys.executable
BACKEND_DIR = ROOT / "backend"
BACKEND_MAIN = BACKEND_DIR / "main.py"

backend_proc = None

def _bg_start_backend():
    global backend_proc
    backend_proc = start_backend()


def start_backend():
    """Launch FastAPI backend as a subprocess if not already running."""
    import urllib.request
    # Check if already running
    try:
        urllib.request.urlopen("http://127.0.0.1:8000/api/health", timeout=2)
        print("[Main] Backend already running.")
        return None
    except Exception:
        pass

    print("[Main] Starting FastAPI backend...")
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT)

    proc = subprocess.Popen(
        [PYTHON, "-m", "uvicorn", "main:app",
         "--host", "127.0.0.1", "--port", "8000", "--log-level", "warning"],
        cwd=str(BACKEND_DIR),
        env=env,
        creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == "win32" else 0,
    )
    # Wait for backend to come up (max 15s)
    for _ in range(30):
        time.sleep(0.5)
        try:
            urllib.request.urlopen("http://127.0.0.1:8000/api/health", timeout=1)
            print("[Main] Backend is ready.")
            return proc
        except Exception:
            pass
    print("[Main] WARNING: Backend did not start in time. Continuing anyway.")
    return proc


def main():
    print("=" * 50)
    print("  CHASE Desktop Pet  v1.0")
    print("=" * 50)

    # 1. Load settings
    settings = load_settings()
    print(f"[Main] Settings loaded: pos=({settings['x']}, {settings['y']}), "
          f"size={settings['size']}")

    # 2. Start backend (non-blocking)
    backend_thread = threading.Thread(
        target=_bg_start_backend,
        daemon=True, name="BackendStarter"
    )
    backend_thread.start()

    # 3. Create pet window
    print("[Main] Creating pet window...")
    pet = PetWindow(settings)

    # 4. Create chat panel
    chat = ChatPanel(pet.root, settings)
    chat.on_state_change = lambda state: pet.root.after(
        0, lambda: pet.set_character_state(state)
    )
    pet.chat_panel_obj = chat

    # 5. Create movement controller
    mc = MovementController(pet)
    pet.movement_controller = mc

    # 6. Create mouse tracker
    mt = MouseTracker(pet)
    pet.mouse_tracker = mt

    # 7. Create tray icon
    tray = TrayIcon(pet)
    pet.tray_icon = tray

    # 8. Set exit callback
    def on_exit():
        print("[Main] CHASE is shutting down...")
        tray.stop()
        mt.stop()
        mc.stop()
        # Save settings
        s = load_settings()
        s["x"] = pet.win_x
        s["y"] = pet.win_y
        save_settings(s)
        # Shutdown backend
        global backend_proc
        if backend_proc:
            try:
                backend_proc.terminate()
            except Exception:
                pass
        print("[Main] Goodbye!")

    pet.on_exit_callback = on_exit

    # 9. Start background components
    print("[Main] Starting movement controller...")
    mc.start()

    print("[Main] Starting mouse tracker...")
    mt.start()

    print("[Main] Starting tray icon...")
    tray.start()

    print("[Main] CHASE is ready!")
    print("[Main] - Double-click character to chat")
    print("[Main] - Right-click for menu")
    print("[Main] - Drag to move")

    # 10. Run main loop
    pet.run()


if __name__ == "__main__":
    main()

