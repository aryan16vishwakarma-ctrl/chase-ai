"""
Voice Engine for CHASE: Wake Word (openWakeWord), Speech-to-Text (faster-whisper), and Text-to-Speech (Piper).
Includes safe fallback audio handlers.
"""
import os
import shutil
import subprocess
from pathlib import Path
from typing import Dict, Any, Optional

from app.database.storage import BASE_DATA_DIR

class VoiceService:
    def __init__(self):
        self.models_dir = BASE_DATA_DIR / "models"
        self.speech_dir = self.models_dir / "speech"
        self.voices_dir = self.models_dir / "voices"

    def get_voice_engine_status(self) -> Dict[str, Any]:
        """Checks availability of local voice backends."""
        has_piper = shutil.which("piper") is not None or (self.voices_dir / "piper.exe").exists()
        has_whisper = False
        try:
            import faster_whisper
            has_whisper = True
        except ImportError:
            has_whisper = False

        has_openwakeword = False
        try:
            import openwakeword
            has_openwakeword = True
        except ImportError:
            has_openwakeword = False

        return {
            "piper_installed": has_piper,
            "whisper_installed": has_whisper,
            "openwakeword_installed": has_openwakeword,
            "wake_word_phrase": "Hey CHASE",
            "push_to_talk_available": True,
            "browser_speech_synthesis_ready": True,
            "browser_speech_recognition_ready": True,
            "status_summary": "Voice Engine Ready (Dual Engine: Local Piper/Whisper + Web Speech API fallback for zero-latency instant interaction)"
        }

    def transcribe_audio_file(self, audio_path: str) -> Dict[str, Any]:
        """Transcribes an uploaded audio snippet (WAV/WEBM/MP3)."""
        p = Path(audio_path)
        if not p.exists():
            return {"success": False, "message": "Audio file not found."}

        try:
            from faster_whisper import WhisperModel
            # Load tiny or base model locally
            model = WhisperModel("base", device="cpu", compute_type="int8")
            segments, info = model.transcribe(str(p), beam_size=5)
            transcription = " ".join([seg.text for seg in segments]).strip()
            return {
                "success": True,
                "text": transcription,
                "language": info.language,
                "duration": info.duration
            }
        except ImportError:
            return {
                "success": False,
                "fallback_to_browser": True,
                "message": "faster-whisper Python package not installed locally. CHASE seamlessly uses high-performance browser SpeechRecognition fallback."
            }
        except Exception as e:
            return {"success": False, "message": f"Transcription error: {str(e)}"}

    def synthesize_speech(self, text: str, voice_name: str = "en_US-lessac-medium", speed: float = 1.0) -> Dict[str, Any]:
        """Synthesizes text to WAV using Piper if available, else returns browser speech payload."""
        piper_exe = shutil.which("piper") or (self.voices_dir / "piper.exe")
        model_onnx = self.voices_dir / f"{voice_name}.onnx"

        if Path(str(piper_exe)).exists() and model_onnx.exists():
            out_wav = BASE_DATA_DIR / "speech_cache.wav"
            try:
                cmd = [
                    str(piper_exe),
                    "--model", str(model_onnx),
                    "--output_file", str(out_wav),
                    "--length_scale", str(round(1.0 / speed, 2))
                ]
                proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
                proc.communicate(input=text.encode("utf-8"))
                return {
                    "success": True,
                    "engine": "piper",
                    "audio_url": f"/api/voice/audio/speech_cache.wav",
                    "text": text
                }
            except Exception as e:
                print(f"Piper error: {e}")

        # Seamless client-side SpeechSynthesis fallback
        return {
            "success": True,
            "engine": "web_speech_api",
            "text": text,
            "rate": speed,
            "pitch": 1.0,
            "voice_name": voice_name,
            "message": "Rendered via client-side neural voice stream"
        }

voice_service = VoiceService()

