"""
FastAPI Router for GOKU Connected Apps & Personal Account Integration.
"""
from fastapi import APIRouter, Request, Query, HTTPException, Depends
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any, List

from .security import token_vault
from .google_service import google_service
from .spotify_service import spotify_service
from .offline_cache import offline_cache
from .tool_registry import tool_registry

router = APIRouter(prefix="/api/connected-apps", tags=["connected-apps"])

class CredentialsPayload(BaseModel):
    service: str  # "google" or "spotify"
    client_id: str
    client_secret: Optional[str] = ""

class ToolExecPayload(BaseModel):
    tool_name: str
    arguments: Optional[Dict[str, Any]] = {}

class SummarizeRequest(BaseModel):
    query: Optional[str] = ""
    count: Optional[int] = 5

@router.get("/status")
async def get_all_status():
    """Retrieve connection and account status for all integrated apps."""
    g_status = google_service.get_status()
    s_status = spotify_service.get_status()
    online = offline_cache.is_online()

    return {
        "is_online": online,
        "services": {
            "gmail": {
                "name": "Gmail",
                "connected": g_status["connected"],
                "configured": g_status["configured"],
                "account": g_status["email"],
                "display_name": g_status["name"],
                "scopes": [s for s in g_status["scopes"] if "gmail" in s.lower()],
                "category": "communication",
                "icon": "mail"
            },
            "calendar": {
                "name": "Google Calendar",
                "connected": g_status["connected"],
                "configured": g_status["configured"],
                "account": g_status["email"],
                "display_name": g_status["name"],
                "scopes": [s for s in g_status["scopes"] if "calendar" in s.lower()],
                "category": "productivity",
                "icon": "calendar"
            },
            "drive": {
                "name": "Google Drive",
                "connected": g_status["connected"],
                "configured": g_status["configured"],
                "account": g_status["email"],
                "display_name": g_status["name"],
                "scopes": [s for s in g_status["scopes"] if "drive" in s.lower()],
                "category": "storage",
                "icon": "folder"
            },
            "spotify": {
                "name": "Spotify",
                "connected": s_status["connected"],
                "configured": s_status["configured"],
                "account": s_status["display_name"],
                "user_id": s_status["user_id"],
                "product": s_status["product"],
                "scopes": s_status["scopes"],
                "category": "entertainment",
                "icon": "music"
            }
        }
    }

@router.get("/credentials")
async def get_credentials(service: str = Query(...)):
    """Retrieve existing Client ID and redirect URI info for setup guidance."""
    service = service.lower()
    redirect_uri = "http://localhost:8000/api/connected-apps/oauth/callback"
    if service in ["google", "gmail", "calendar", "drive"]:
        creds = google_service.get_client_credentials()
        return {
            "service": "google",
            "client_id": creds.get("client_id", ""),
            "has_secret": bool(creds.get("client_secret", "")),
            "configured": bool(creds.get("client_id", "") and "YOUR_GOOGLE_CLIENT_ID" not in creds.get("client_id", "")),
            "redirect_uri": redirect_uri
        }
    elif service == "spotify":
        creds = spotify_service.get_client_credentials()
        return {
            "service": "spotify",
            "client_id": creds.get("client_id", ""),
            "has_secret": bool(creds.get("client_secret", "")),
            "configured": bool(creds.get("client_id", "") and "YOUR_SPOTIFY_CLIENT_ID" not in creds.get("client_id", "")),
            "redirect_uri": redirect_uri
        }
    else:
        raise HTTPException(status_code=400, detail=f"Unsupported service '{service}'")

@router.post("/credentials")
async def save_credentials(payload: CredentialsPayload):
    """Securely store OAuth Client ID / Secret in Windows DPAPI vault and os.environ."""
    import os
    from pathlib import Path
    service = payload.service.lower()
    if service not in ["google", "spotify"]:
        raise HTTPException(status_code=400, detail="Service must be 'google' or 'spotify'")
    
    clean_id = payload.client_id.strip()
    clean_secret = payload.client_secret.strip() if payload.client_secret else ""

    success = token_vault.store_client_config(service, {
        "client_id": clean_id,
        "client_secret": clean_secret
    })

    # Propagate to os.environ for immediate zero-restart availability
    if service == "google":
        os.environ["GOOGLE_CLIENT_ID"] = clean_id
        if clean_secret:
            os.environ["GOOGLE_CLIENT_SECRET"] = clean_secret
    elif service == "spotify":
        os.environ["SPOTIFY_CLIENT_ID"] = clean_id
        if clean_secret:
            os.environ["SPOTIFY_CLIENT_SECRET"] = clean_secret

    return {"success": success, "message": f"{service.capitalize()} credentials securely saved with Windows DPAPI."}

@router.get("/oauth/authorize")
async def get_authorization_url(service: str = Query(...), host_url: str = Query("http://localhost:8000")):
    """Initiate OAuth flow and return the official authorization URL."""
    service = service.lower()
    redirect_uri = f"{host_url.rstrip('/')}/api/connected-apps/oauth/callback"

    if service in ["google", "gmail", "calendar", "drive"]:
        res = google_service.generate_auth_url(redirect_uri=redirect_uri)
        return {
            "success": True,
            "configured": res.get("configured", True),
            "auth_url": res["url"],
            "state": res["state"],
            "service": "google",
            "message": "Ready" if res.get("configured", True) else "Google Client ID required"
        }
    elif service == "spotify":
        res = spotify_service.generate_auth_url(redirect_uri=redirect_uri)
        return {
            "success": True,
            "configured": res.get("configured", True),
            "auth_url": res["url"],
            "state": res["state"],
            "service": "spotify",
            "message": "Ready" if res.get("configured", True) else "Spotify Client ID required"
        }
    else:
        raise HTTPException(status_code=400, detail=f"Unsupported service '{service}'")

@router.get("/oauth/callback", response_class=HTMLResponse)
async def oauth_callback(code: Optional[str] = None, state: Optional[str] = None, error: Optional[str] = None):
    """Handle the OAuth redirect callback from Google or Spotify."""
    if error:
        return HTMLResponse(content=f"""
        <html>
        <body style="font-family: Segoe UI, sans-serif; background: #0d1117; color: #f85149; text-align: center; padding: 60px;">
            <h2 style="font-size: 28px;">Authorization Cancelled or Failed</h2>
            <p style="color: #c9d1d9;">{error}</p>
            <p style="color: #8b949e;">You can close this window and try again from GOKU.</p>
        </body>
        </html>
        """, status_code=400)

    if not code or not state:
        return HTMLResponse(content="<h2>Missing code or state parameter.</h2>", status_code=400)

    # Figure out which service by checking state in vault
    session = token_vault._pending_oauth.get(state)
    if not session:
        return HTMLResponse(content="""
        <html>
        <body style="font-family: Segoe UI, sans-serif; background: #0d1117; color: #f85149; text-align: center; padding: 60px;">
            <h2>Session Expired or Invalid State</h2>
            <p style="color: #8b949e;">The authorization session timed out. Please initiate connection again from GOKU.</p>
        </body>
        </html>
        """, status_code=400)

    service = session.get("service", "google")
    redirect_uri = session.get("redirect_uri") or "http://localhost:8000/api/connected-apps/oauth/callback"

    if service == "google":
        res = await google_service.exchange_code(code=code, state=state, redirect_uri=redirect_uri)
    else:
        res = await spotify_service.exchange_code(code=code, state=state, redirect_uri=redirect_uri)

    if not res.get("success"):
        return HTMLResponse(content=f"""
        <html>
        <body style="font-family: Segoe UI, sans-serif; background: #0d1117; color: #f85149; text-align: center; padding: 60px;">
            <h2>Connection Error</h2>
            <p>{res.get('error')}</p>
        </body>
        </html>
        """, status_code=400)

    app_name = "Google (Gmail, Calendar, Drive)" if service == "google" else "Spotify"
    return HTMLResponse(content=f"""
    <html>
    <head><title>GOKU Connected Successfully</title></head>
    <body style="font-family: 'Segoe UI', sans-serif; background: #0d1117; color: #c9d1d9; text-align: center; padding: 80px 20px;">
        <div style="max-width: 500px; margin: 0 auto; background: #161b22; border: 1px solid #30363d; border-radius: 14px; padding: 40px; box-shadow: 0 10px 30px rgba(0,0,0,0.5);">
            <div style="font-size: 48px; margin-bottom: 16px;">⚡</div>
            <h2 style="color: #58a6ff; margin-bottom: 8px; font-weight: 800;">{app_name} Connected!</h2>
            <p style="color: #7ee787; font-size: 15px; margin-bottom: 24px;">GOKU AI is now authenticated and ready to take your voice commands.</p>
            <p style="color: #8b949e; font-size: 13px;">Credentials have been securely encrypted with Windows DPAPI.</p>
            <div style="margin-top: 30px;">
                <button onclick="window.close()" style="background: #238636; color: white; border: none; padding: 10px 24px; border-radius: 8px; font-weight: 600; cursor: pointer;">Close Tab</button>
            </div>
        </div>
        <script>
            setTimeout(() => {{ window.close(); }}, 3500);
        </script>
    </body>
    </html>
    """)

@router.post("/disconnect")
async def disconnect_app(service: str = Query(...)):
    """Disconnect an app and wipe credentials."""
    service = service.lower()
    if service in ["google", "gmail", "calendar", "drive"]:
        return await google_service.disconnect()
    elif service == "spotify":
        return await spotify_service.disconnect()
    else:
        raise HTTPException(status_code=400, detail="Invalid service.")

@router.post("/test")
async def test_connection(service: str = Query(...)):
    """Validate connection and ping remote API."""
    service = service.lower()
    if service in ["google", "gmail"]:
        msgs = await google_service.gmail_get_messages(max_results=1)
        if msgs.get("success"):
            return {"success": True, "message": "Successfully connected to Gmail API!"}
        return {"success": False, "message": msgs.get("error")}
    elif service == "calendar":
        evs = await google_service.calendar_get_events(max_results=1)
        if evs.get("success"):
            return {"success": True, "message": "Successfully connected to Google Calendar API!"}
        return {"success": False, "message": evs.get("error")}
    elif service == "drive":
        files = await google_service.drive_search_files(max_results=1)
        if files.get("success"):
            return {"success": True, "message": "Successfully connected to Google Drive API!"}
        return {"success": False, "message": files.get("error")}
    elif service == "spotify":
        devices = await spotify_service.get_devices()
        if devices.get("success"):
            return {"success": True, "message": f"Successfully connected to Spotify API! ({len(devices.get('devices', []))} devices detected)"}
        return {"success": False, "message": devices.get("error")}
    return {"success": False, "message": "Unknown service."}

@router.post("/tool-exec")
async def execute_tool(payload: ToolExecPayload):
    """Directly execute a connected tool."""
    res = await tool_registry.execute(payload.tool_name, payload.arguments or {})
    return res

@router.post("/summarize-emails")
async def summarize_emails(payload: SummarizeRequest):
    """Fetch recent emails and generate an intelligent summary."""
    res = await google_service.gmail_get_messages(query=payload.query or "", max_results=payload.count or 5)
    if not res.get("success"):
        return res

    messages = res.get("messages", [])
    if not messages:
        return {"success": True, "summary": "No matching emails found in your inbox.", "count": 0}

    # Format summaries
    items = []
    for idx, m in enumerate(messages, 1):
        items.append(f"{idx}. From: {m['from']} | Subject: {m['subject']}\n   Preview: {m['snippet']}")

    summary_text = f"Here is a summary of your latest {len(messages)} emails:\n\n" + "\n\n".join(items)
    return {
        "success": True,
        "summary": summary_text,
        "count": len(messages),
        "messages": messages
    }

