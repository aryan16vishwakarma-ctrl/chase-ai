"""
CHASE Offline Voice Command Engine 2.0 — Core Microphone & Vosk Manager.
- Single microphone owner with thread-safe audio queue.
- Captures at 16 kHz mono PCM, or resamples from device native sample rate.
- Supports Push-to-Talk, Wake Word ("Hey CHASE"), Silence Detection, and Timeout.
- Never crashes at import time if no model is installed yet.
- Gates microphone recognition while offline TTS is speaking.
"""
import asyncio
import json
import queue
import threading
import time
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional

import numpy as np
import sounddevice as sd
from scipy.signal import resample_poly
from vosk import KaldiRecognizer, Model

from app.voice.intents import execute_intent
from app.voice.model_manager import model_manager
from app.voice.tts import tts_worker

TARGET_SAMPLE_RATE = 16000
WAKE_PHRASES = ("hey chase", "ok chase", "okay chase", "hi chase", "chase")


class VoiceEngineManager:
    def __init__(self):
        self.state: str = "IDLE"  # IDLE, LISTENING, RECOGNIZING, PROCESSING, EXECUTING, SPEAKING, ERROR, OFFLINE_READY
        self.enabled: bool = True
        self.selected_device: Optional[int] = None
        self.sensitivity: float = 0.015  # RMS threshold for speech activity
        self.recording_timeout: float = 10.0
        self.silence_timeout: float = 1.8
        self.wake_word_enabled: bool = False
        self.shortcut: str = "Ctrl+Shift+Space"

        self._model: Optional[Model] = None
        self._loaded_model_lang: Optional[str] = None
        self._model_lock = threading.Lock()
        self._mic_lock = threading.Lock()

        self._is_listening: bool = False
        self._tts_muted: bool = False
        self._audio_queue: queue.Queue = queue.Queue(maxsize=200)
        self._capture_thread: Optional[threading.Thread] = None
        self._wake_thread: Optional[threading.Thread] = None
        self._wake_stop_event = threading.Event()

        self.last_transcript: str = ""
        self.partial_transcript: str = ""
        self.audio_level: float = 0.0
        self.last_error: Optional[str] = None
        self.history: List[Dict[str, Any]] = []
        self.error_logs: List[Dict[str, str]] = []

        self._ws_clients: List[Any] = []
        self._loop: Optional[asyncio.AbstractEventLoop] = None

        # Wire TTS echo-gate hooks
        tts_worker.set_hooks(on_start=self._on_tts_start, on_end=self._on_tts_end)

        # Verify model availability at startup without crashing
        self._refresh_initial_state()

    def _refresh_initial_state(self):
        lang = model_manager.get_any_installed_language()
        if lang:
            model_manager.selected_language = lang
            self.state = "OFFLINE_READY"
        else:
            self.state = "IDLE"

    def set_event_loop(self, loop: asyncio.AbstractEventLoop):
        self._loop = loop

    def register_ws(self, ws: Any):
        if ws not in self._ws_clients:
            self._ws_clients.append(ws)

    def unregister_ws(self, ws: Any):
        if ws in self._ws_clients:
            self._ws_clients.remove(ws)

    def _emit_event(self, event_type: str, payload: Dict[str, Any]):
        if not self._ws_clients or not self._loop:
            return
        msg = json.dumps({"type": event_type, "timestamp": datetime.now().isoformat(), **payload})
        for ws in list(self._ws_clients):
            try:
                asyncio.run_coroutine_threadsafe(ws.send_text(msg), self._loop)
            except Exception:
                pass

    def _set_state(self, new_state: str, detail: Optional[str] = None):
        self.state = new_state
        self._emit_event("state", {"state": new_state, "detail": detail})

    def _record_error(self, msg: str):
        self.last_error = msg
        self.error_logs.insert(0, {"time": datetime.now().strftime("%H:%M:%S"), "message": msg})
        self.error_logs = self.error_logs[:30]
        self._emit_event("error", {"message": msg})

    def _on_tts_start(self, text: str):
        self._tts_muted = True
        self._set_state("SPEAKING", text)

    def _on_tts_end(self):
        self._tts_muted = False
        if not self._is_listening:
            self._set_state("OFFLINE_READY" if self._model else "IDLE")

    def list_input_devices(self) -> List[Dict[str, Any]]:
        """Enumerate Windows audio input devices via sounddevice."""
        try:
            devices = sd.query_devices()
            default_in = sd.default.device[0] if isinstance(sd.default.device, (list, tuple)) else sd.default.device
            inputs = []
            for idx, dev in enumerate(devices):
                if dev.get("max_input_channels", 0) > 0:
                    inputs.append({
                        "index": idx,
                        "name": dev["name"],
                        "default_samplerate": int(dev.get("default_samplerate", 16000)),
                        "is_default": idx == default_in,
                    })
            return inputs
        except Exception as e:
            self._record_error(f"Device enumeration failed: {e}")
            return []

    def ensure_model_loaded(self, lang: Optional[str] = None) -> bool:
        """Load the selected Vosk model once and keep it in memory."""
        target_lang = lang or model_manager.selected_language
        with self._model_lock:
            if self._model is not None and self._loaded_model_lang == target_lang:
                return True
            path = model_manager.find_model_path(target_lang)
            if not path:
                # Try any installed model
                alt = model_manager.get_any_installed_language()
                if alt:
                    target_lang = alt
                    path = model_manager.find_model_path(alt)
            if not path:
                self._record_error(f"No local Vosk model installed for '{target_lang}'. Please download or import a model in Voice Engine.")
                self._set_state("ERROR", "No speech model installed")
                return False
            try:
                self._model = Model(str(path))
                self._loaded_model_lang = target_lang
                model_manager.selected_language = target_lang
                self.last_error = None
                return True
            except Exception as e:
                self._record_error(f"Failed to load Vosk model from {path}: {e}")
                self._set_state("ERROR", str(e))
                return False

    def _resolve_device_samplerate(self, device_idx: Optional[int]) -> int:
        try:
            sd.check_input_settings(device=device_idx, samplerate=TARGET_SAMPLE_RATE, channels=1, dtype="float32")
            return TARGET_SAMPLE_RATE
        except Exception:
            info = sd.query_devices(device_idx, "input")
            return int(info.get("default_samplerate", 44100))

    @staticmethod
    def _to_16k_pcm(indata: np.ndarray, src_rate: int) -> bytes:
        mono = indata[:, 0] if indata.ndim > 1 else indata
        if src_rate != TARGET_SAMPLE_RATE:
            from math import gcd
            g = gcd(TARGET_SAMPLE_RATE, src_rate)
            mono = resample_poly(mono, TARGET_SAMPLE_RATE // g, src_rate // g)
        clipped = np.clip(mono, -1.0, 1.0)
        return (clipped * 32767.0).astype(np.int16).tobytes()

    def get_status(self) -> Dict[str, Any]:
        models = model_manager.list_models()
        devices = self.list_input_devices()
        installed_any = any(m["installed"] for m in models)
        ready = installed_any and len(devices) > 0
        return {
            "state": self.state,
            "enabled": self.enabled,
            "ready": ready,
            "is_listening": self._is_listening,
            "wake_word_enabled": self.wake_word_enabled,
            "wake_phrase": "Hey CHASE",
            "selected_language": model_manager.selected_language,
            "model_loaded": self._model is not None,
            "selected_device": self.selected_device,
            "microphone_count": len(devices),
            "microphone_permission": len(devices) > 0,
            "sensitivity": self.sensitivity,
            "shortcut": self.shortcut,
            "audio_level": round(self.audio_level, 4),
            "partial_transcript": self.partial_transcript,
            "last_transcript": self.last_transcript,
            "last_error": self.last_error,
            "tts": tts_worker.get_status(),
            "offline_capable": True,
        }

    def start_listening(self, device: Optional[int] = None) -> Dict[str, Any]:
        """Start Push-to-Talk microphone capture and live Vosk recognition."""
        if not self.enabled:
            return {"success": False, "message": "Voice Engine is disabled."}
        if self._is_listening:
            return {"success": True, "message": "Already listening.", "state": self.state}

        # Stop TTS if currently speaking so user can interrupt
        if tts_worker.is_speaking():
            tts_worker.stop()
            time.sleep(0.15)

        if not self.ensure_model_loaded():
            return {"success": False, "message": self.last_error or "No speech model installed."}

        dev_idx = device if device is not None else self.selected_device
        self.partial_transcript = ""
        self._is_listening = True
        self._set_state("LISTENING", "Listening for command...")

        self._capture_thread = threading.Thread(
            target=self._ptt_capture_loop, args=(dev_idx,), daemon=True, name="ChasePTTCapture"
        )
        self._capture_thread.start()
        return {"success": True, "state": "LISTENING"}

    def stop_listening(self) -> Dict[str, Any]:
        """Stop Push-to-Talk capture and let the worker finalize & execute."""
        if not self._is_listening:
            return {"success": True, "state": self.state}
        self._is_listening = False
        return {"success": True, "state": "RECOGNIZING"}

    def cancel(self) -> Dict[str, Any]:
        """Cancel current listening without executing a command."""
        self._is_listening = False
        self.partial_transcript = ""
        self.audio_level = 0.0
        self._set_state("OFFLINE_READY" if self._model else "IDLE", "Cancelled")
        return {"success": True, "state": self.state}

    def _ptt_capture_loop(self, dev_idx: Optional[int]):
        if not self._mic_lock.acquire(timeout=2.0):
            self._is_listening = False
            self._record_error("Microphone is busy with another session.")
            self._set_state("ERROR", self.last_error)
            return

        # Drain stale queue items
        while not self._audio_queue.empty():
            try:
                self._audio_queue.get_nowait()
            except queue.Empty:
                break

        recognizer = KaldiRecognizer(self._model, TARGET_SAMPLE_RATE)
        recognizer.SetWords(True)
        final_chunks: List[str] = []

        try:
            src_rate = self._resolve_device_samplerate(dev_idx)
            start_time = time.monotonic()
            last_voice_time = start_time
            heard_speech = False

            def _cb(indata, frames, time_info, status):
                if self._tts_muted or not self._is_listening:
                    return
                rms = float(np.sqrt(np.mean(np.square(indata))))
                self.audio_level = min(1.0, rms * 10.0)
                pcm = self._to_16k_pcm(indata, src_rate)
                try:
                    self._audio_queue.put_nowait((pcm, rms))
                except queue.Full:
                    pass

            with sd.InputStream(
                samplerate=src_rate,
                device=dev_idx,
                channels=1,
                dtype="float32",
                blocksize=int(src_rate * 0.1),
                callback=_cb,
            ):
                while self._is_listening:
                    now = time.monotonic()
                    if now - start_time > self.recording_timeout:
                        break
                    if heard_speech and (now - last_voice_time > self.silence_timeout):
                        break

                    try:
                        pcm, rms = self._audio_queue.get(timeout=0.1)
                    except queue.Empty:
                        continue

                    self._emit_event("audio_level", {"level": round(self.audio_level, 3)})
                    if rms >= self.sensitivity:
                        heard_speech = True
                        last_voice_time = now

                    if recognizer.AcceptWaveform(pcm):
                        res = json.loads(recognizer.Result())
                        txt = (res.get("text") or "").strip()
                        if txt:
                            final_chunks.append(txt)
                            self.partial_transcript = " ".join(final_chunks)
                            self._emit_event("partial", {"text": self.partial_transcript})
                    else:
                        part = json.loads(recognizer.PartialResult()).get("partial", "").strip()
                        if part:
                            combined = (" ".join(final_chunks) + " " + part).strip()
                            self.partial_transcript = combined
                            self._emit_event("partial", {"text": combined})

            self._is_listening = False
            self.audio_level = 0.0
            self._set_state("RECOGNIZING", "Finalizing transcript...")
            tail = json.loads(recognizer.FinalResult()).get("text", "").strip()
            if tail:
                final_chunks.append(tail)
            full_text = " ".join(final_chunks).strip()
            self.last_transcript = full_text
            self._emit_event("final", {"text": full_text})

            if full_text:
                self._handle_recognized_command(full_text)
            else:
                self._set_state("OFFLINE_READY", "No speech detected")

        except Exception as e:
            self._is_listening = False
            self.audio_level = 0.0
            self._record_error(f"Microphone capture failed: {e}")
            self._set_state("ERROR", str(e))
        finally:
            self._mic_lock.release()

    def _handle_recognized_command(self, text: str) -> Dict[str, Any]:
        self._set_state("PROCESSING", text)
        self._set_state("EXECUTING", text)
        result = execute_intent(text)

        entry = {
            "time": datetime.now().strftime("%H:%M:%S"),
            "transcript": text,
            "intent": result.get("intent"),
            "success": result.get("success"),
            "response": result.get("response"),
            "navigate": result.get("navigate"),
            "character_action": result.get("character_action"),
            "character_state": result.get("character_state"),
        }
        self.history.insert(0, entry)
        self.history = self.history[:50]
        self._emit_event("execution", entry)

        reply = result.get("response") or ""
        if reply:
            tts_worker.speak(reply, interrupt=True)
        else:
            self._set_state("OFFLINE_READY" if self._model else "IDLE")
        return result

    def execute_text_command(self, text: str, speak: bool = True) -> Dict[str, Any]:
        """Text fallback connected to the exact same local intent router."""
        clean = (text or "").strip()
        if not clean:
            return {"success": False, "response": "Empty command."}
        self.last_transcript = clean
        if speak:
            return self._handle_recognized_command(clean)
        result = execute_intent(clean)
        entry = {
            "time": datetime.now().strftime("%H:%M:%S"),
            "transcript": clean,
            "intent": result.get("intent"),
            "success": result.get("success"),
            "response": result.get("response"),
            "navigate": result.get("navigate"),
            "character_action": result.get("character_action"),
            "character_state": result.get("character_state"),
        }
        self.history.insert(0, entry)
        self.history = self.history[:50]
        self._emit_event("execution", entry)
        return result

    def test_microphone(self, duration: float = 1.5, device: Optional[int] = None) -> Dict[str, Any]:
        """Test opening the microphone and measuring non-silent audio."""
        dev_idx = device if device is not None else self.selected_device
        if not self._mic_lock.acquire(timeout=1.5):
            return {"success": False, "message": "Microphone is currently in use."}
        try:
            rate = self._resolve_device_samplerate(dev_idx)
            recording = sd.rec(int(duration * rate), samplerate=rate, channels=1, dtype="float32", device=dev_idx)
            sd.wait()
            rms = float(np.sqrt(np.mean(np.square(recording))))
            peak = float(np.max(np.abs(recording)))
            return {
                "success": True,
                "samplerate": rate,
                "rms": round(rms, 5),
                "peak": round(peak, 5),
                "non_silent": peak > 0.002,
                "message": f"Captured {duration}s at {rate}Hz (peak={peak:.4f}).",
            }
        except Exception as e:
            self._record_error(f"Microphone test error: {e}")
            return {"success": False, "message": str(e)}
        finally:
            self._mic_lock.release()

    def set_wake_word(self, enabled: bool) -> Dict[str, Any]:
        if enabled and not self.ensure_model_loaded():
            return {"success": False, "enabled": False, "message": self.last_error or "Model required for wake word."}
        self.wake_word_enabled = enabled
        if enabled:
            if self._wake_thread is None or not self._wake_thread.is_alive():
                self._wake_stop_event.clear()
                self._wake_thread = threading.Thread(target=self._wake_word_loop, daemon=True, name="ChaseWakeWord")
                self._wake_thread.start()
        else:
            self._wake_stop_event.set()
        return {"success": True, "enabled": self.wake_word_enabled}

    def _wake_word_loop(self):
        """Lightweight Vosk phrase detector for 'Hey CHASE'."""
        while not self._wake_stop_event.is_set() and self.wake_word_enabled:
            if self._is_listening or self._tts_muted or self._model is None:
                time.sleep(0.25)
                continue
            if not self._mic_lock.acquire(blocking=False):
                time.sleep(0.25)
                continue
            try:
                src_rate = self._resolve_device_samplerate(self.selected_device)
                rec = KaldiRecognizer(self._model, TARGET_SAMPLE_RATE)
                q_wake: queue.Queue = queue.Queue(maxsize=50)

                def _cb(indata, frames, ti, st):
                    if not self._wake_stop_event.is_set() and not self._is_listening and not self._tts_muted:
                        try:
                            q_wake.put_nowait(self._to_16k_pcm(indata, src_rate))
                        except queue.Full:
                            pass

                with sd.InputStream(
                    samplerate=src_rate,
                    device=self.selected_device,
                    channels=1,
                    dtype="float32",
                    blocksize=int(src_rate * 0.15),
                    callback=_cb,
                ):
                    while not self._wake_stop_event.is_set() and self.wake_word_enabled and not self._is_listening:
                        if self._tts_muted:
                            time.sleep(0.1)
                            continue
                        try:
                            pcm = q_wake.get(timeout=0.2)
                        except queue.Empty:
                            continue
                        if rec.AcceptWaveform(pcm):
                            txt = (json.loads(rec.Result()).get("text") or "").lower()
                        else:
                            txt = (json.loads(rec.PartialResult()).get("partial") or "").lower()
                        if any(p in txt for p in WAKE_PHRASES):
                            self._emit_event("wake_word", {"phrase": txt})
                            break
            except Exception as e:
                self._record_error(f"Wake-word listener error: {e}")
                time.sleep(1.0)
            finally:
                self._mic_lock.release()

            # Trigger Push-to-Talk listening after releasing mic lock
            if not self._wake_stop_event.is_set() and self.wake_word_enabled and not self._is_listening:
                self.start_listening()
                time.sleep(0.5)


voice_manager = VoiceEngineManager()
