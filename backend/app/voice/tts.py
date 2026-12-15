"""
Offline Text-to-Speech (TTS) Worker for CHASE Voice Engine 2.0.
Uses Windows SAPI5 via pyttsx3 in a dedicated background thread.
Redirects comtypes cache to writable local storage to avoid AppData permission errors.
Gates microphone recognition during playback so CHASE never hears itself.
"""
import os
import queue
import threading
import time
from typing import Callable, Dict, Any, List, Optional

from app.database.storage import BASE_DATA_DIR

# Ensure comtypes cache points to a writable workspace/data directory
_COMTYPES_CACHE = BASE_DATA_DIR / "cache" / "comtypes"
_COMTYPES_CACHE.mkdir(parents=True, exist_ok=True)
try:
    import comtypes.client
    comtypes.client.gen_dir = str(_COMTYPES_CACHE)
except Exception:
    pass


class OfflineTTSWorker:
    def __init__(self):
        self._queue: queue.Queue = queue.Queue()
        self._stop_event = threading.Event()
        self._speaking = False
        self._rate: int = 175
        self._volume: float = 1.0
        self._voice_id: Optional[str] = None
        self._engine = None
        self._on_start: Optional[Callable[[str], None]] = None
        self._on_end: Optional[Callable[[], None]] = None
        self._last_error: Optional[str] = None
        self._worker = threading.Thread(target=self._run_loop, daemon=True, name="ChaseTTSWorker")
        self._worker.start()

    def set_hooks(self, on_start: Optional[Callable[[str], None]], on_end: Optional[Callable[[], None]]):
        self._on_start = on_start
        self._on_end = on_end

    def is_speaking(self) -> bool:
        return self._speaking

    def get_status(self) -> Dict[str, Any]:
        return {
            "available": self._last_error is None,
            "engine": "pyttsx3_sapi5",
            "speaking": self._speaking,
            "rate": self._rate,
            "volume": self._volume,
            "voice_id": self._voice_id,
            "error": self._last_error,
        }

    def list_voices(self) -> List[Dict[str, str]]:
        """Enumerate locally installed Windows SAPI voices."""
        try:
            import pyttsx3
            eng = pyttsx3.init("sapi5")
            voices = eng.getProperty("voices") or []
            result = []
            for v in voices:
                result.append({
                    "id": str(getattr(v, "id", "")),
                    "name": str(getattr(v, "name", "Windows Voice")),
                    "languages": str(getattr(v, "languages", "")),
                })
            return result
        except Exception as e:
            self._last_error = str(e)
            return []

    def configure(self, rate: Optional[int] = None, volume: Optional[float] = None, voice_id: Optional[str] = None):
        if rate is not None:
            self._rate = max(80, min(320, int(rate)))
        if volume is not None:
            self._volume = max(0.0, min(1.0, float(volume)))
        if voice_id is not None:
            self._voice_id = voice_id

    def speak(self, text: str, interrupt: bool = True) -> Dict[str, Any]:
        clean = (text or "").strip()
        if not clean:
            return {"success": False, "message": "Empty speech text"}
        if interrupt:
            self.stop()
        self._queue.put(clean)
        return {"success": True, "engine": "pyttsx3_sapi5", "text": clean}

    def stop(self):
        """Interrupt current speech and clear pending queue."""
        while not self._queue.empty():
            try:
                self._queue.get_nowait()
            except queue.Empty:
                break
        if self._engine is not None and self._speaking:
            try:
                self._engine.stop()
            except Exception:
                pass

    def _run_loop(self):
        import pythoncom
        pythoncom.CoInitialize()
        try:
            import pyttsx3
            self._engine = pyttsx3.init("sapi5")
        except Exception as e:
            self._last_error = f"SAPI5 init failed: {e}"
            return

        while not self._stop_event.is_set():
            try:
                text = self._queue.get(timeout=0.25)
            except queue.Empty:
                continue

            self._speaking = True
            if self._on_start:
                try:
                    self._on_start(text)
                except Exception:
                    pass

            try:
                self._engine.setProperty("rate", self._rate)
                self._engine.setProperty("volume", self._volume)
                if self._voice_id:
                    self._engine.setProperty("voice", self._voice_id)
                self._engine.say(text)
                self._engine.runAndWait()
                self._last_error = None
            except Exception as e:
                self._last_error = str(e)
            finally:
                # Short echo cooldown before re-enabling microphone
                time.sleep(0.3)
                self._speaking = False
                if self._on_end:
                    try:
                        self._on_end()
                    except Exception:
                        pass


tts_worker = OfflineTTSWorker()
