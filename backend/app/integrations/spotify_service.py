"""
Spotify Integration Service for GOKU:
Official Spotify Web API with OAuth 2.0 PKCE flow, playback control, search, and device routing.
"""
import os
import time
import urllib.parse
from typing import Optional, Dict, Any, List
import httpx

from .security import token_vault
from .offline_cache import offline_cache

SPOTIFY_AUTH_URL = "https://accounts.spotify.com/authorize"
SPOTIFY_TOKEN_URL = "https://accounts.spotify.com/api/token"
SPOTIFY_API_BASE = "https://api.spotify.com/v1"

SPOTIFY_SCOPES = [
    "user-read-playback-state",
    "user-modify-playback-state",
    "user-read-currently-playing",
    "user-read-recently-played",
    "playlist-read-private",
    "playlist-read-collaborative",
    "user-library-read"
]

class SpotifyIntegrationService:
    def __init__(self):
        self.service_name = "spotify"

    def get_client_credentials(self) -> Dict[str, str]:
        """Retrieve Client ID and optional Client Secret."""
        cfg = token_vault.get_client_config(self.service_name)
        client_id = cfg.get("client_id") or os.getenv("SPOTIFY_CLIENT_ID", "")
        client_secret = cfg.get("client_secret") or os.getenv("SPOTIFY_CLIENT_SECRET", "")
        return {"client_id": client_id.strip(), "client_secret": client_secret.strip()}

    def get_status(self) -> Dict[str, Any]:
        """Check Spotify connection status and user details."""
        tokens = token_vault.get_tokens(self.service_name)
        creds = self.get_client_credentials()
        has_creds = bool(creds.get("client_id"))

        if not tokens or not tokens.get("refresh_token"):
            return {
                "connected": False,
                "service": "spotify",
                "configured": has_creds,
                "user_id": None,
                "display_name": None,
                "product": None,
                "scopes": [],
                "is_online": offline_cache.is_online()
            }

        return {
            "connected": True,
            "service": "spotify",
            "configured": has_creds,
            "user_id": tokens.get("user_id"),
            "display_name": tokens.get("display_name", "Spotify User"),
            "product": tokens.get("product", "unknown"),
            "scopes": tokens.get("scopes", []),
            "expires_at": tokens.get("expires_at"),
            "is_online": offline_cache.is_online()
        }

    def generate_auth_url(self, redirect_uri: str) -> Dict[str, str]:
        """Generate Spotify OAuth Authorization URL with PKCE (RFC 7636)."""
        creds = self.get_client_credentials()
        client_id = creds.get("client_id")
        if not client_id:
            client_id = "YOUR_SPOTIFY_CLIENT_ID"

        session = token_vault.create_oauth_session(self.service_name, redirect_uri=redirect_uri)
        state = session["state"]
        code_challenge = session["challenge"]

        params = {
            "client_id": client_id,
            "response_type": "code",
            "redirect_uri": redirect_uri,
            "state": state,
            "scope": " ".join(SPOTIFY_SCOPES),
            "code_challenge_method": "S256",
            "code_challenge": code_challenge
        }
        url = f"{SPOTIFY_AUTH_URL}?{urllib.parse.urlencode(params)}"
        return {"url": url, "state": state}

    async def exchange_code(self, code: str, state: str, redirect_uri: str) -> Dict[str, Any]:
        """Exchange authorization code using PKCE code_verifier."""
        session = token_vault.validate_and_consume_state(state)
        if not session:
            return {"success": False, "error": "Invalid or expired OAuth state token."}

        creds = self.get_client_credentials()
        client_id = creds.get("client_id")

        data = {
            "client_id": client_id,
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": redirect_uri,
            "code_verifier": session.get("verifier")
        }

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                res = await client.post(
                    SPOTIFY_TOKEN_URL,
                    data=data,
                    headers={"Content-Type": "application/x-www-form-urlencoded"}
                )
                if res.status_code != 200:
                    return {"success": False, "error": f"Spotify token error: {res.text}"}

                token_data = res.json()
                access_token = token_data.get("access_token")
                refresh_token = token_data.get("refresh_token")
                expires_in = token_data.get("expires_in", 3600)

                # Fetch profile
                display_name = "Spotify User"
                user_id = ""
                product = "free"
                try:
                    p_res = await client.get(
                        f"{SPOTIFY_API_BASE}/me",
                        headers={"Authorization": f"Bearer {access_token}"}
                    )
                    if p_res.status_code == 200:
                        p_data = p_res.json()
                        display_name = p_data.get("display_name", "Spotify User")
                        user_id = p_data.get("id", "")
                        product = p_data.get("product", "free")
                except Exception:
                    pass

                old = token_vault.get_tokens(self.service_name) or {}
                final_refresh = refresh_token or old.get("refresh_token")

                token_payload = {
                    "access_token": access_token,
                    "refresh_token": final_refresh,
                    "expires_at": time.time() + expires_in,
                    "scopes": token_data.get("scope", "").split(" "),
                    "display_name": display_name,
                    "user_id": user_id,
                    "product": product,
                    "updated_at": time.time()
                }

                token_vault.store_tokens(self.service_name, token_payload)
                return {
                    "success": True,
                    "display_name": display_name,
                    "user_id": user_id,
                    "product": product
                }
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def get_valid_access_token(self) -> Optional[str]:
        """Automatically refresh expired Spotify token."""
        tokens = token_vault.get_tokens(self.service_name)
        if not tokens:
            return None

        access_token = tokens.get("access_token")
        expires_at = tokens.get("expires_at", 0)
        refresh_token = tokens.get("refresh_token")

        if access_token and (expires_at - time.time() > 60):
            return access_token

        if not refresh_token:
            return None

        creds = self.get_client_credentials()
        data = {
            "client_id": creds.get("client_id"),
            "grant_type": "refresh_token",
            "refresh_token": refresh_token
        }

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                res = await client.post(
                    SPOTIFY_TOKEN_URL,
                    data=data,
                    headers={"Content-Type": "application/x-www-form-urlencoded"}
                )
                if res.status_code == 200:
                    data_json = res.json()
                    tokens["access_token"] = data_json.get("access_token")
                    tokens["expires_at"] = time.time() + data_json.get("expires_in", 3600)
                    if data_json.get("refresh_token"):
                        tokens["refresh_token"] = data_json.get("refresh_token")
                    token_vault.store_tokens(self.service_name, tokens)
                    return tokens["access_token"]
        except Exception as e:
            print(f"[SpotifyService] Error refreshing token: {e}")

        return None

    async def disconnect(self) -> Dict[str, Any]:
        """Disconnect Spotify and remove credentials."""
        token_vault.delete_tokens(self.service_name)
        return {"success": True, "message": "Spotify account disconnected successfully."}

    # =========================================================================
    # SPOTIFY PLAYBACK & CATALOG API
    # =========================================================================

    async def get_currently_playing(self) -> Dict[str, Any]:
        """Fetch current playing track and playback state."""
        if not offline_cache.is_online():
            cached = offline_cache.get_cache("spotify_recent")
            return {
                "success": False,
                "is_playing": False,
                "is_offline": True,
                "error": "You are offline. Live Spotify playback state requires internet.",
                "cached_recent": cached[:3] if cached else []
            }

        token = await self.get_valid_access_token()
        if not token:
            return {"success": False, "error": "Spotify is not connected. Please connect your Spotify account."}

        url = f"{SPOTIFY_API_BASE}/me/player"
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                res = await client.get(url, headers={"Authorization": f"Bearer {token}"})
                if res.status_code == 204 or not res.text:
                    return {"success": True, "is_playing": False, "message": "No active playback on Spotify."}
                if res.status_code != 200:
                    return {"success": False, "error": res.text}

                data = res.json()
                item = data.get("item") or {}
                artists = [a.get("name") for a in item.get("artists", [])]
                device = data.get("device", {})

                playback_info = {
                    "success": True,
                    "is_playing": data.get("is_playing", False),
                    "track_name": item.get("name", "Unknown Track"),
                    "artists": artists,
                    "artist_string": ", ".join(artists),
                    "album": item.get("album", {}).get("name", ""),
                    "album_art": (item.get("album", {}).get("images", [{}])[0].get("url") if item.get("album", {}).get("images") else None),
                    "progress_ms": data.get("progress_ms", 0),
                    "duration_ms": item.get("duration_ms", 0),
                    "device_name": device.get("name", "Unknown Device"),
                    "device_type": device.get("type", "Speaker"),
                    "volume_percent": device.get("volume_percent", 50),
                    "uri": item.get("uri")
                }
                return playback_info
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def get_devices(self) -> Dict[str, Any]:
        """List available playback devices."""
        token = await self.get_valid_access_token()
        if not token:
            return {"success": False, "error": "Spotify not connected."}

        url = f"{SPOTIFY_API_BASE}/me/player/devices"
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                res = await client.get(url, headers={"Authorization": f"Bearer {token}"})
                if res.status_code == 200:
                    devices = res.json().get("devices", [])
                    return {"success": True, "devices": devices}
                return {"success": False, "error": res.text}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def search_tracks(self, query: str, limit: int = 8) -> Dict[str, Any]:
        """Search Spotify tracks by song name or artist."""
        token = await self.get_valid_access_token()
        if not token:
            return {"success": False, "error": "Spotify not connected."}

        url = f"{SPOTIFY_API_BASE}/search"
        params = {"q": query, "type": "track", "limit": limit}
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                res = await client.get(url, params=params, headers={"Authorization": f"Bearer {token}"})
                if res.status_code != 200:
                    return {"success": False, "error": res.text}
                items = res.json().get("tracks", {}).get("items", [])
                tracks = []
                for it in items:
                    artists = [a.get("name") for a in it.get("artists", [])]
                    tracks.append({
                        "name": it.get("name"),
                        "artists": artists,
                        "artist_string": ", ".join(artists),
                        "album": it.get("album", {}).get("name"),
                        "uri": it.get("uri"),
                        "duration_ms": it.get("duration_ms"),
                        "image": it.get("album", {}).get("images", [{}])[0].get("url") if it.get("album", {}).get("images") else None
                    })
                return {"success": True, "tracks": tracks, "count": len(tracks)}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def search_playlists(self, query: str, limit: int = 6) -> Dict[str, Any]:
        """Search Spotify playlists."""
        token = await self.get_valid_access_token()
        if not token:
            return {"success": False, "error": "Spotify not connected."}

        url = f"{SPOTIFY_API_BASE}/search"
        params = {"q": query, "type": "playlist", "limit": limit}
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                res = await client.get(url, params=params, headers={"Authorization": f"Bearer {token}"})
                if res.status_code != 200:
                    return {"success": False, "error": res.text}
                items = res.json().get("playlists", {}).get("items", [])
                playlists = []
                for p in items:
                    if p:
                        playlists.append({
                            "name": p.get("name"),
                            "description": p.get("description"),
                            "uri": p.get("uri"),
                            "tracks_total": p.get("tracks", {}).get("total", 0),
                            "image": p.get("images", [{}])[0].get("url") if p.get("images") else None
                        })
                return {"success": True, "playlists": playlists}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def play_track(self, query_or_uri: str) -> Dict[str, Any]:
        """Play track by name or URI."""
        token = await self.get_valid_access_token()
        if not token:
            return {"success": False, "error": "Spotify not connected."}

        uri = query_or_uri
        track_name = query_or_uri
        if not query_or_uri.startswith("spotify:track:"):
            # Search track first
            s_res = await self.search_tracks(query_or_uri, limit=1)
            if not s_res.get("success") or not s_res.get("tracks"):
                return {"success": False, "error": f"Could not find any track matching '{query_or_uri}' on Spotify."}
            best_match = s_res["tracks"][0]
            uri = best_match["uri"]
            track_name = f"{best_match['name']} by {best_match['artist_string']}"

        url = f"{SPOTIFY_API_BASE}/me/player/play"
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                res = await client.put(url, json={"uris": [uri]}, headers={"Authorization": f"Bearer {token}"})
                if res.status_code in [200, 204]:
                    return {"success": True, "message": f"Now playing '{track_name}' on Spotify!", "uri": uri}
                
                # Check if device not active
                if res.status_code == 404:
                    return {
                        "success": False,
                        "error": "No active Spotify device found. Please open Spotify on your PC or phone first."
                    }
                if res.status_code == 403:
                    return {
                        "success": False,
                        "error": "Spotify Premium is required for direct remote playback control via Web API."
                    }
                return {"success": False, "error": res.text}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def play_playlist(self, query_or_uri: str) -> Dict[str, Any]:
        """Play playlist by name or URI."""
        token = await self.get_valid_access_token()
        if not token:
            return {"success": False, "error": "Spotify not connected."}

        uri = query_or_uri
        name = query_or_uri
        if not query_or_uri.startswith("spotify:playlist:"):
            p_res = await self.search_playlists(query_or_uri, limit=1)
            if not p_res.get("success") or not p_res.get("playlists"):
                return {"success": False, "error": f"Could not find playlist '{query_or_uri}' on Spotify."}
            best = p_res["playlists"][0]
            uri = best["uri"]
            name = best["name"]

        url = f"{SPOTIFY_API_BASE}/me/player/play"
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                res = await client.put(url, json={"context_uri": uri}, headers={"Authorization": f"Bearer {token}"})
                if res.status_code in [200, 204]:
                    return {"success": True, "message": f"Playing playlist '{name}' on Spotify!", "uri": uri}
                if res.status_code == 404:
                    return {"success": False, "error": "No active Spotify device found. Please start Spotify on your PC or phone."}
                return {"success": False, "error": res.text}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def pause_playback(self) -> Dict[str, Any]:
        """Pause Spotify playback."""
        token = await self.get_valid_access_token()
        if not token:
            return {"success": False, "error": "Spotify not connected."}

        url = f"{SPOTIFY_API_BASE}/me/player/pause"
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                res = await client.put(url, headers={"Authorization": f"Bearer {token}"})
                if res.status_code in [200, 204]:
                    return {"success": True, "message": "Spotify paused."}
                return {"success": False, "error": res.text}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def resume_playback(self) -> Dict[str, Any]:
        """Resume Spotify playback."""
        token = await self.get_valid_access_token()
        if not token:
            return {"success": False, "error": "Spotify not connected."}

        url = f"{SPOTIFY_API_BASE}/me/player/play"
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                res = await client.put(url, headers={"Authorization": f"Bearer {token}"})
                if res.status_code in [200, 204]:
                    return {"success": True, "message": "Spotify playback resumed!"}
                return {"success": False, "error": res.text}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def skip_track(self, direction: str = "next") -> Dict[str, Any]:
        """Skip to next or previous track."""
        token = await self.get_valid_access_token()
        if not token:
            return {"success": False, "error": "Spotify not connected."}

        endpoint = "next" if direction == "next" else "previous"
        url = f"{SPOTIFY_API_BASE}/me/player/{endpoint}"
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                res = await client.post(url, headers={"Authorization": f"Bearer {token}"})
                if res.status_code in [200, 204]:
                    return {"success": True, "message": f"Skipped to {direction} track on Spotify."}
                return {"success": False, "error": res.text}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def set_volume(self, volume_percent: int) -> Dict[str, Any]:
        """Set Spotify volume (0 - 100)."""
        token = await self.get_valid_access_token()
        if not token:
            return {"success": False, "error": "Spotify not connected."}

        vol = max(0, min(100, volume_percent))
        url = f"{SPOTIFY_API_BASE}/me/player/volume?volume_percent={vol}"
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                res = await client.put(url, headers={"Authorization": f"Bearer {token}"})
                if res.status_code in [200, 204]:
                    return {"success": True, "message": f"Spotify volume set to {vol}%."}
                return {"success": False, "error": res.text}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def get_recently_played(self, limit: int = 10) -> Dict[str, Any]:
        """Fetch recently played tracks and cache them."""
        token = await self.get_valid_access_token()
        if not token:
            cached = offline_cache.get_cache("spotify_recent")
            if cached:
                return {"success": True, "tracks": cached, "is_offline": True, "source": "local_cache"}
            return {"success": False, "error": "Spotify not connected."}

        url = f"{SPOTIFY_API_BASE}/me/player/recently-played?limit={limit}"
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                res = await client.get(url, headers={"Authorization": f"Bearer {token}"})
                if res.status_code != 200:
                    return {"success": False, "error": res.text}
                items = res.json().get("items", [])
                tracks = []
                for it in items:
                    tr = it.get("track", {})
                    artists = [a.get("name") for a in tr.get("artists", [])]
                    tracks.append({
                        "name": tr.get("name"),
                        "artists": artists,
                        "artist_string": ", ".join(artists),
                        "played_at": it.get("played_at"),
                        "uri": tr.get("uri"),
                        "image": tr.get("album", {}).get("images", [{}])[0].get("url") if tr.get("album", {}).get("images") else None
                    })
                offline_cache.set_cache("spotify_recent", tracks)
                return {"success": True, "tracks": tracks, "is_offline": False}
        except Exception as e:
            return {"success": False, "error": str(e)}


spotify_service = SpotifyIntegrationService()

