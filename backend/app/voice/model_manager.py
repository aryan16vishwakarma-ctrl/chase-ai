"""
Local Vosk Speech Model Manager for CHASE Voice Engine 2.0.
Supports en-us, en-in, and hi models stored locally.
Never downloads models automatically during ordinary voice commands.
"""
import os
import shutil
import zipfile
import urllib.request
from pathlib import Path
from typing import Dict, Any, List, Optional

from app.database.storage import BASE_DATA_DIR

SPEECH_MODELS_DIR = BASE_DATA_DIR / "models" / "speech"
FALLBACK_MODELS_DIR = Path.home() / ".voice_models"

MODEL_CATALOG: Dict[str, Dict[str, str]] = {
    "en-us": {
        "id": "en-us",
        "name": "English (US) — Small",
        "folder": "vosk-model-small-en-us-0.15",
        "url": "https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip",
        "size_mb": "40",
    },
    "en-in": {
        "id": "en-in",
        "name": "Indian English — Small",
        "folder": "vosk-model-small-en-in-0.4",
        "url": "https://alphacephei.com/vosk/models/vosk-model-small-en-in-0.4.zip",
        "size_mb": "36",
    },
    "hi": {
        "id": "hi",
        "name": "Hindi — Small",
        "folder": "vosk-model-small-hi-0.22",
        "url": "https://alphacephei.com/vosk/models/vosk-model-small-hi-0.22.zip",
        "size_mb": "42",
    },
}


def validate_vosk_model_dir(model_dir: Path) -> bool:
    """Validate that an extracted directory looks like a genuine Vosk model."""
    if not model_dir.exists() or not model_dir.is_dir():
        return False
    has_am = (model_dir / "am" / "final.mdl").exists() or (model_dir / "final.mdl").exists()
    has_conf = (model_dir / "conf" / "mfcc.conf").exists() or (model_dir / "conf" / "model.conf").exists()
    has_graph = (model_dir / "graph").exists() or (model_dir / "ivector").exists()
    return has_am and (has_conf or has_graph)


class SpeechModelManager:
    def __init__(self):
        SPEECH_MODELS_DIR.mkdir(parents=True, exist_ok=True)
        self.selected_language: str = "en-us"
        self.download_progress: Dict[str, Any] = {}

    def _search_roots(self) -> List[Path]:
        roots = [SPEECH_MODELS_DIR]
        if FALLBACK_MODELS_DIR.exists():
            roots.append(FALLBACK_MODELS_DIR)
        return roots

    def find_model_path(self, lang: str) -> Optional[Path]:
        """Locate and validate a local Vosk model directory for the given language."""
        meta = MODEL_CATALOG.get(lang)
        folder_name = meta["folder"] if meta else None
        lang_norm = lang.lower().replace("_", "-")

        for root in self._search_roots():
            if not root.exists():
                continue
            if folder_name:
                direct = root / folder_name
                if validate_vosk_model_dir(direct):
                    return direct
            # Scan subdirectories for matching language tag
            for child in root.iterdir():
                if child.is_dir() and lang_norm in child.name.lower() and validate_vosk_model_dir(child):
                    return child
        return None

    def list_models(self) -> List[Dict[str, Any]]:
        """Return status of all supported speech models."""
        items = []
        for lang_id, meta in MODEL_CATALOG.items():
            path = self.find_model_path(lang_id)
            items.append({
                "id": lang_id,
                "name": meta["name"],
                "folder": meta["folder"],
                "url": meta["url"],
                "size_mb": meta["size_mb"],
                "installed": path is not None,
                "path": str(path) if path else None,
                "selected": self.selected_language == lang_id,
                "downloading": self.download_progress.get(lang_id, {}).get("active", False),
                "progress": self.download_progress.get(lang_id, {}).get("percent", 0),
            })
        return items

    def get_any_installed_language(self) -> Optional[str]:
        """Return the selected language if installed, else the first installed model."""
        if self.find_model_path(self.selected_language):
            return self.selected_language
        for lang_id in MODEL_CATALOG:
            if self.find_model_path(lang_id):
                return lang_id
        return None

    def download_model(self, lang: str) -> Dict[str, Any]:
        """Download and extract a Vosk model on explicit user request."""
        if lang not in MODEL_CATALOG:
            return {"success": False, "message": f"Unknown model language: {lang}"}

        existing = self.find_model_path(lang)
        if existing:
            return {"success": True, "message": f"Model '{lang}' is already installed at {existing}", "path": str(existing)}

        meta = MODEL_CATALOG[lang]
        url = meta["url"]
        zip_path = SPEECH_MODELS_DIR / f"{meta['folder']}.zip"
        self.download_progress[lang] = {"active": True, "percent": 0}

        try:
            def _reporthook(block_num, block_size, total_size):
                if total_size > 0:
                    pct = min(100, int(block_num * block_size * 100 / total_size))
                    self.download_progress[lang] = {"active": True, "percent": pct}

            urllib.request.urlretrieve(url, str(zip_path), reporthook=_reporthook)

            with zipfile.ZipFile(zip_path, "r") as zf:
                zf.extractall(SPEECH_MODELS_DIR)

            if zip_path.exists():
                zip_path.unlink()

            extracted = self.find_model_path(lang)
            self.download_progress[lang] = {"active": False, "percent": 100}
            if not extracted:
                return {"success": False, "message": "Downloaded archive did not contain a valid Vosk model."}
            return {"success": True, "message": f"Model {meta['name']} installed successfully.", "path": str(extracted)}
        except Exception as e:
            self.download_progress[lang] = {"active": False, "percent": 0}
            if zip_path.exists():
                try:
                    zip_path.unlink()
                except Exception:
                    pass
            return {"success": False, "message": f"Failed to download model: {str(e)}"}

    def import_model(self, source_path: str, lang: str = "en-us") -> Dict[str, Any]:
        """Manually import an already-downloaded Vosk model folder or .zip archive."""
        src = Path(source_path.strip().strip('"'))
        if not src.exists():
            return {"success": False, "message": f"Source path does not exist: {src}"}

        try:
            if src.is_file() and src.suffix.lower() == ".zip":
                with zipfile.ZipFile(src, "r") as zf:
                    zf.extractall(SPEECH_MODELS_DIR)
                found = self.find_model_path(lang)
                if found:
                    return {"success": True, "message": f"Imported model from zip to {found}", "path": str(found)}
                return {"success": False, "message": "Zip extracted, but no valid Vosk model directory was found."}

            if src.is_dir():
                if not validate_vosk_model_dir(src):
                    return {"success": False, "message": f"Directory '{src}' is not a valid Vosk model (missing am/final.mdl or conf)."}
                dest = SPEECH_MODELS_DIR / src.name
                if dest.exists():
                    shutil.rmtree(dest)
                shutil.copytree(src, dest)
                return {"success": True, "message": f"Imported model to {dest}", "path": str(dest)}

            return {"success": False, "message": "Provide a valid Vosk model folder or .zip file."}
        except Exception as e:
            return {"success": False, "message": f"Import failed: {str(e)}"}


model_manager = SpeechModelManager()
