"""
Local Offline Cache and Network Connectivity Detection for GOKU Connected Apps.
Ensures assistant continues operating gracefully when offline without making false claims.
"""
import os
import json
import time
import socket
from typing import Optional, Dict, Any, List

class OfflineCacheManager:
    def __init__(self, cache_dir: Optional[str] = None):
        if cache_dir is None:
            self.cache_dir = os.path.abspath(
                os.path.join(os.path.dirname(__file__), "..", "..", "..", "data", "cache")
            )
        else:
            self.cache_dir = cache_dir
        os.makedirs(self.cache_dir, exist_ok=True)
        self._last_network_check: float = 0
        self._is_online_cached: bool = True

    def is_online(self, force_check: bool = False) -> bool:
        """Fast non-blocking connectivity check."""
        now = time.time()
        if not force_check and (now - self._last_network_check) < 10.0:
            return self._is_online_cached

        try:
            # Quick DNS probe to reliable public resolver
            socket.setdefaulttimeout(1.5)
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.connect(("8.8.8.8", 53))
            s.close()
            self._is_online_cached = True
        except Exception:
            self._is_online_cached = False

        self._last_network_check = now
        return self._is_online_cached

    def _get_path(self, namespace: str) -> str:
        return os.path.join(self.cache_dir, f"{namespace}_cache.json")

    def set_cache(self, namespace: str, data: Any, ttl_seconds: int = 86400):
        """Save data to local disk cache."""
        try:
            payload = {
                "timestamp": time.time(),
                "ttl": ttl_seconds,
                "data": data
            }
            with open(self._get_path(namespace), "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2, default=str)
        except Exception as e:
            print(f"[OfflineCache] Failed to write cache for {namespace}: {e}")

    def get_cache(self, namespace: str) -> Optional[Any]:
        """Retrieve data from local cache."""
        path = self._get_path(namespace)
        if not os.path.exists(path):
            return None
        try:
            with open(path, "r", encoding="utf-8") as f:
                payload = json.load(f)
            return payload.get("data")
        except Exception as e:
            print(f"[OfflineCache] Failed to read cache for {namespace}: {e}")
            return None

    def get_cache_info(self, namespace: str) -> Dict[str, Any]:
        path = self._get_path(namespace)
        if not os.path.exists(path):
            return {"exists": False, "age_seconds": None, "timestamp": None}
        try:
            with open(path, "r", encoding="utf-8") as f:
                payload = json.load(f)
            ts = payload.get("timestamp", 0)
            return {
                "exists": True,
                "age_seconds": round(time.time() - ts, 1),
                "timestamp": ts
            }
        except Exception:
            return {"exists": False, "age_seconds": None, "timestamp": None}


offline_cache = OfflineCacheManager()

