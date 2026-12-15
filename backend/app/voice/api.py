"""
FastAPI REST & WebSocket API for CHASE Offline Voice Command Engine 2.0.
Restricted to localhost usage via FastAPI host binding.
"""
import asyncio
from typing import Any, Dict, Optional

from fastapi import APIRouter, BackgroundTasks, WebSocket, WebSocketDisconnect
from pydantic import BaseModel

from app.voice.diagnostics import run_all_diagnostics
from app.voice.manager import voice_manager
from app.voice.model_manager import model_manager
from app.voice.tts import tts_worker

router = APIRouter(tags=["Voice Engine 2.0"])


class StartVoiceInput(BaseModel):
    device: Optional[int] = None


class ExecuteCommandInput(BaseModel):
    text: str
    speak: bool = True


class ModelActionInput(BaseModel):
    language: str


class ImportModelInput(BaseModel):
    source_path: str
    language: str = "en-us"


class WakeWordInput(BaseModel):
    enabled: bool


class VoiceConfigInput(BaseModel):
    enabled: Optional[bool] = None
    selected_device: Optional[int] = None
    sensitivity: Optional[float] = None
    language: Optional[str] = None
    shortcut: Optional[str] = None
    tts_rate: Optional[int] = None
    tts_volume: Optional[float] = None
    tts_voice_id: Optional[str] = None


class TestTTSInput(BaseModel):
    text: Optional[str] = "Hello! CHASE offline voice engine is ready."


@router.get("/api/voice/status")
def get_voice_status():
    return voice_manager.get_status()


@router.get("/api/voice/devices")
def get_voice_devices():
    return {"devices": voice_manager.list_input_devices()}


@router.get("/api/voice/models")
def get_voice_models():
    return {
        "selected": model_manager.selected_language,
        "models": model_manager.list_models(),
    }


@router.post("/api/voice/models/download")
def download_voice_model(data: ModelActionInput, background_tasks: BackgroundTasks):
    background_tasks.add_task(model_manager.download_model, data.language)
    return {"success": True, "started": True, "language": data.language, "message": f"Downloading {data.language} model in background..."}


@router.post("/api/voice/models/select")
def select_voice_model(data: ModelActionInput):
    ok = voice_manager.ensure_model_loaded(data.language)
    return {
        "success": ok,
        "selected": model_manager.selected_language,
        "message": f"Loaded {model_manager.selected_language}" if ok else (voice_manager.last_error or "Model not installed"),
    }


@router.post("/api/voice/models/import")
def import_voice_model(data: ImportModelInput):
    return model_manager.import_model(data.source_path, data.language)


@router.post("/api/voice/start")
def start_voice(data: Optional[StartVoiceInput] = None):
    return voice_manager.start_listening(device=data.device if data else None)


@router.post("/api/voice/stop")
def stop_voice():
    return voice_manager.stop_listening()


@router.post("/api/voice/cancel")
def cancel_voice():
    return voice_manager.cancel()


@router.post("/api/voice/test-microphone")
def test_microphone():
    return voice_manager.test_microphone(duration=1.5)


@router.post("/api/voice/test-recognition")
def test_recognition():
    return voice_manager.start_listening()


@router.post("/api/voice/test-tts")
def test_tts(data: Optional[TestTTSInput] = None):
    msg = data.text if data and data.text else "Hello! CHASE offline voice engine is ready."
    return tts_worker.speak(msg, interrupt=True)


@router.get("/api/voice/tts/voices")
def list_tts_voices():
    return {"voices": tts_worker.list_voices()}


@router.post("/api/voice/tts/stop")
def stop_tts():
    tts_worker.stop()
    return {"success": True}


@router.post("/api/voice/execute")
def execute_voice_command(data: ExecuteCommandInput):
    return voice_manager.execute_text_command(data.text, speak=data.speak)


@router.get("/api/voice/history")
def get_voice_history():
    return {
        "history": voice_manager.history,
        "errors": voice_manager.error_logs,
    }


@router.post("/api/voice/diagnostics")
def run_voice_diagnostics(live_mic: bool = False):
    return run_all_diagnostics(run_live_mic_tests=live_mic)


@router.post("/api/voice/wake-word")
def toggle_wake_word(data: WakeWordInput):
    return voice_manager.set_wake_word(data.enabled)


@router.post("/api/voice/config")
def update_voice_config(data: VoiceConfigInput):
    if data.enabled is not None:
        voice_manager.enabled = data.enabled
        if not data.enabled:
            voice_manager.set_wake_word(False)
            voice_manager.cancel()
    if data.selected_device is not None:
        voice_manager.selected_device = data.selected_device
    if data.sensitivity is not None:
        voice_manager.sensitivity = max(0.002, min(0.2, float(data.sensitivity)))
    if data.shortcut is not None:
        voice_manager.shortcut = data.shortcut
    if data.language is not None:
        voice_manager.ensure_model_loaded(data.language)
    if data.tts_rate is not None or data.tts_volume is not None or data.tts_voice_id is not None:
        tts_worker.configure(rate=data.tts_rate, volume=data.tts_volume, voice_id=data.tts_voice_id)
    return {"success": True, "status": voice_manager.get_status()}


@router.websocket("/ws/voice")
async def voice_websocket(ws: WebSocket):
    await ws.accept()
    voice_manager.set_event_loop(asyncio.get_running_loop())
    voice_manager.register_ws(ws)
    try:
        await ws.send_json({"type": "status", **voice_manager.get_status()})
        while True:
            # Keep connection alive and handle optional ping/commands
            raw = await ws.receive_text()
            if raw == "ping":
                await ws.send_text('{"type":"pong"}')
    except WebSocketDisconnect:
        pass
    finally:
        voice_manager.unregister_ws(ws)
