"""
Windows DPAPI Token Security & OAuth State Manager.
Secures refresh tokens, access tokens, and API credentials using native Windows DPAPI (CryptProtectData).
"""
import os
import json
import base64
import hashlib
import secrets
import time
import ctypes
from ctypes import wintypes
from typing import Optional, Dict, Any

# Windows DPAPI structures
class DATA_BLOB(ctypes.Structure):
    _fields_ = [('cbData', wintypes.DWORD), ('pbData', ctypes.POINTER(ctypes.c_byte))]

crypt32 = ctypes.windll.crypt32
kernel32 = ctypes.windll.kernel32

def _dpapi_protect(data: bytes, description: str = "Goku_Connected_App_Secret") -> bytes:
    """Encrypt byte data using Windows DPAPI (current logged-in user key)."""
    in_bytes = (ctypes.c_byte * len(data))(*data)
    in_blob = DATA_BLOB(len(data), in_bytes)
    out_blob = DATA_BLOB()
    # CRYPTPROTECT_UI_FORBIDDEN = 0x1
    if not crypt32.CryptProtectData(ctypes.byref(in_blob), description, None, None, None, 0x1, ctypes.byref(out_blob)):
        raise RuntimeError("Windows DPAPI CryptProtectData failed.")
    out_data = ctypes.string_at(out_blob.pbData, out_blob.cbData)
    kernel32.LocalFree(out_blob.pbData)
    return out_data

def _dpapi_unprotect(data: bytes) -> bytes:
    """Decrypt byte data using Windows DPAPI."""
    in_bytes = (ctypes.c_byte * len(data))(*data)
    in_blob = DATA_BLOB(len(data), in_bytes)
    out_blob = DATA_BLOB()
    if not crypt32.CryptUnprotectData(ctypes.byref(in_blob), None, None, None, None, 0x1, ctypes.byref(out_blob)):
        raise RuntimeError("Windows DPAPI CryptUnprotectData failed.")
    out_data = ctypes.string_at(out_blob.pbData, out_blob.cbData)
    kernel32.LocalFree(out_blob.pbData)
    return out_data


class SecureTokenVault:
    def __init__(self, storage_dir: Optional[str] = None):
        if storage_dir is None:
            base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "data", "credentials"))
            self.storage_dir = base_dir
        else:
            self.storage_dir = storage_dir
        os.makedirs(self.storage_dir, exist_ok=True)
        self._pending_oauth: Dict[str, Dict[str, Any]] = {}

    def _get_path(self, service: str) -> str:
        return os.path.join(self.storage_dir, f"{service.lower()}_vault.dat")

    def _get_config_path(self, service: str) -> str:
        return os.path.join(self.storage_dir, f"{service.lower()}_client_config.dat")

    def store_tokens(self, service: str, token_data: Dict[str, Any]) -> bool:
        """Store OAuth tokens encrypted with Windows DPAPI."""
        try:
            raw = json.dumps(token_data).encode("utf-8")
            encrypted = _dpapi_protect(raw, f"Goku_{service}_Token")
            with open(self._get_path(service), "wb") as f:
                f.write(encrypted)
            return True
        except Exception as e:
            print(f"[SecureTokenVault] Error storing tokens for {service}: {e}")
            return False

    def get_tokens(self, service: str) -> Optional[Dict[str, Any]]:
        """Retrieve and decrypt OAuth tokens using Windows DPAPI."""
        path = self._get_path(service)
        if not os.path.exists(path):
            return None
        try:
            with open(path, "rb") as f:
                encrypted = f.read()
            decrypted = _dpapi_unprotect(encrypted)
            return json.loads(decrypted.decode("utf-8"))
        except Exception as e:
            print(f"[SecureTokenVault] Error reading tokens for {service}: {e}")
            return None

    def delete_tokens(self, service: str) -> bool:
        """Securely wipe token file."""
        path = self._get_path(service)
        if os.path.exists(path):
            try:
                # Overwrite before unlinking
                with open(path, "wb") as f:
                    f.write(os.urandom(256))
                os.remove(path)
                return True
            except Exception as e:
                print(f"[SecureTokenVault] Error deleting tokens for {service}: {e}")
                return False
        return True

    def is_connected(self, service: str) -> bool:
        tokens = self.get_tokens(service)
        return tokens is not None and bool(tokens.get("access_token") or tokens.get("refresh_token"))

    def store_client_config(self, service: str, config: Dict[str, Any]) -> bool:
        """Store client credentials (Client ID, Client Secret) encrypted with DPAPI."""
        try:
            raw = json.dumps(config).encode("utf-8")
            encrypted = _dpapi_protect(raw, f"Goku_{service}_Config")
            with open(self._get_config_path(service), "wb") as f:
                f.write(encrypted)
            return True
        except Exception as e:
            print(f"[SecureTokenVault] Error storing config for {service}: {e}")
            return False

    def get_client_config(self, service: str) -> Dict[str, Any]:
        """Retrieve decrypted client credentials."""
        path = self._get_config_path(service)
        if not os.path.exists(path):
            # Check environment variables
            env_prefix = service.upper()
            return {
                "client_id": os.getenv(f"{env_prefix}_CLIENT_ID", ""),
                "client_secret": os.getenv(f"{env_prefix}_CLIENT_SECRET", "")
            }
        try:
            with open(path, "rb") as f:
                encrypted = f.read()
            decrypted = _dpapi_unprotect(encrypted)
            return json.loads(decrypted.decode("utf-8"))
        except Exception as e:
            print(f"[SecureTokenVault] Error reading config for {service}: {e}")
            return {}

    # === PKCE & State Validation ===

    def create_oauth_session(self, service: str, redirect_uri: Optional[str] = None) -> Dict[str, str]:
        """Generate cryptographically secure state and PKCE verifier + challenge."""
        state = secrets.token_urlsafe(32)
        verifier = secrets.token_urlsafe(64)
        
        # S256 challenge
        digest = hashlib.sha256(verifier.encode("ascii")).digest()
        challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")

        self._cleanup_stale_sessions()
        self._pending_oauth[state] = {
            "service": service,
            "verifier": verifier,
            "challenge": challenge,
            "redirect_uri": redirect_uri,
            "created_at": time.time()
        }

        return {
            "state": state,
            "verifier": verifier,
            "challenge": challenge,
            "redirect_uri": redirect_uri
        }

    def validate_and_consume_state(self, state: str) -> Optional[Dict[str, Any]]:
        """Validate state token and return associated session data if valid."""
        session = self._pending_oauth.pop(state, None)
        if not session:
            return None
        # Max 10 minutes lifetime
        if time.time() - session.get("created_at", 0) > 600:
            return None
        return session

    def _cleanup_stale_sessions(self):
        now = time.time()
        stale = [k for k, v in self._pending_oauth.items() if now - v.get("created_at", 0) > 600]
        for k in stale:
            self._pending_oauth.pop(k, None)


# Global singleton instance
token_vault = SecureTokenVault()

