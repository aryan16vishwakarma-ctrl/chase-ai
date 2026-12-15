"""
Google Integration Service for GOKU:
Gmail (v1), Google Calendar (v3), Google Drive (v3), and Google OAuth 2.0 with PKCE.
"""
import os
import base64
import email
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import time
import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
import httpx

from dotenv import load_dotenv
load_dotenv()
root_env = Path(__file__).resolve().parent.parent.parent.parent / ".env"
if root_env.exists():
    load_dotenv(dotenv_path=root_env)

from .security import token_vault
from .offline_cache import offline_cache

# Standard Google OAuth endpoints
GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_REVOKE_URL = "https://oauth2.googleapis.com/revoke"
GOOGLE_USERINFO_URL = "https://openidconnect.googleapis.com/v1/userinfo"

# Scopes
GOOGLE_SCOPES = {
    "profile": [
        "openid",
        "https://www.googleapis.com/auth/userinfo.email",
        "https://www.googleapis.com/auth/userinfo.profile"
    ],
    "gmail": [
        "https://www.googleapis.com/auth/gmail.readonly",
        "https://www.googleapis.com/auth/gmail.compose",
        "https://www.googleapis.com/auth/gmail.modify",
        "https://www.googleapis.com/auth/gmail.send"
    ],
    "calendar": [
        "https://www.googleapis.com/auth/calendar.events",
        "https://www.googleapis.com/auth/calendar.readonly"
    ],
    "drive": [
        "https://www.googleapis.com/auth/drive.file",
        "https://www.googleapis.com/auth/drive.readonly",
        "https://www.googleapis.com/auth/drive.metadata.readonly"
    ]
}

class GoogleIntegrationService:
    def __init__(self):
        self.service_name = "google"

    def get_client_credentials(self) -> Dict[str, str]:
        """Retrieve Client ID and Client Secret from DPAPI vault or environment."""
        cfg = token_vault.get_client_config(self.service_name)
        client_id = cfg.get("client_id") or os.getenv("GOOGLE_CLIENT_ID", "")
        client_secret = cfg.get("client_secret") or os.getenv("GOOGLE_CLIENT_SECRET", "")
        return {"client_id": client_id.strip(), "client_secret": client_secret.strip()}

    def get_status(self) -> Dict[str, Any]:
        """Check connection status and account details."""
        tokens = token_vault.get_tokens(self.service_name)
        creds = self.get_client_credentials()
        has_creds = bool(creds.get("client_id"))
        
        if not tokens or not tokens.get("refresh_token"):
            return {
                "connected": False,
                "service": "google",
                "configured": has_creds,
                "email": None,
                "name": None,
                "scopes": [],
                "expires_at": None,
                "is_online": offline_cache.is_online()
            }
        
        return {
            "connected": True,
            "service": "google",
            "configured": has_creds,
            "email": tokens.get("user_email", "Google User"),
            "name": tokens.get("user_name", "Google Account"),
            "picture": tokens.get("user_picture"),
            "scopes": tokens.get("scopes", []),
            "expires_at": tokens.get("expires_at"),
            "is_online": offline_cache.is_online()
        }

    def generate_auth_url(self, redirect_uri: str, app_types: Optional[List[str]] = None) -> Dict[str, Any]:
        """Generate official Google OAuth 2.0 authorization URL with PKCE and state."""
        creds = self.get_client_credentials()
        raw_client_id = creds.get("client_id", "").strip()
        is_configured = bool(raw_client_id and "YOUR_GOOGLE_CLIENT_ID" not in raw_client_id)
        client_id = raw_client_id if is_configured else "YOUR_GOOGLE_CLIENT_ID.apps.googleusercontent.com"

        scopes_to_request = list(GOOGLE_SCOPES["profile"])
        if not app_types:
            app_types = ["gmail", "calendar", "drive"]
        for app in app_types:
            if app in GOOGLE_SCOPES:
                for s in GOOGLE_SCOPES[app]:
                    if s not in scopes_to_request:
                        scopes_to_request.append(s)

        session = token_vault.create_oauth_session(self.service_name, redirect_uri=redirect_uri)
        state = session["state"]
        code_challenge = session["challenge"]

        import urllib.parse
        params = {
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": " ".join(scopes_to_request),
            "access_type": "offline",
            "prompt": "consent",
            "state": state,
            "code_challenge": code_challenge,
            "code_challenge_method": "S256"
        }
        url = f"{GOOGLE_AUTH_URL}?{urllib.parse.urlencode(params)}"
        return {"url": url, "state": state, "configured": is_configured, "success": True}

    async def exchange_code(self, code: str, state: str, redirect_uri: str) -> Dict[str, Any]:
        """Exchange authorization code for refresh and access tokens."""
        session = token_vault.validate_and_consume_state(state)
        if not session:
            return {"success": False, "error": "Invalid or expired OAuth state token (CSRF check failed)."}

        creds = self.get_client_credentials()
        client_id = creds.get("client_id")
        client_secret = creds.get("client_secret")

        data = {
            "code": code,
            "client_id": client_id,
            "client_secret": client_secret,
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code",
            "code_verifier": session.get("verifier")
        }

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                res = await client.post(GOOGLE_TOKEN_URL, data=data)
                if res.status_code != 200:
                    return {"success": False, "error": f"Google Token Exchange Failed: {res.text}"}
                token_resp = res.json()

                access_token = token_resp.get("access_token")
                refresh_token = token_resp.get("refresh_token")
                expires_in = token_resp.get("expires_in", 3600)
                expires_at = time.time() + expires_in

                # Get user profile
                user_email = "Google User"
                user_name = "Google Account"
                user_picture = None
                try:
                    u_res = await client.get(
                        GOOGLE_USERINFO_URL,
                        headers={"Authorization": f"Bearer {access_token}"}
                    )
                    if u_res.status_code == 200:
                        u_info = u_res.json()
                        user_email = u_info.get("email", user_email)
                        user_name = u_info.get("name", user_name)
                        user_picture = u_info.get("picture")
                except Exception:
                    pass

                # Preserve existing refresh token if Google didn't return a new one
                old_tokens = token_vault.get_tokens(self.service_name) or {}
                final_refresh = refresh_token or old_tokens.get("refresh_token")

                token_payload = {
                    "access_token": access_token,
                    "refresh_token": final_refresh,
                    "expires_at": expires_at,
                    "scopes": token_resp.get("scope", "").split(" "),
                    "user_email": user_email,
                    "user_name": user_name,
                    "user_picture": user_picture,
                    "updated_at": time.time()
                }

                token_vault.store_tokens(self.service_name, token_payload)
                return {
                    "success": True,
                    "email": user_email,
                    "name": user_name,
                    "scopes": token_payload["scopes"]
                }
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def get_valid_access_token(self) -> Optional[str]:
        """Return valid access token, automatically refreshing if close to expiry."""
        tokens = token_vault.get_tokens(self.service_name)
        if not tokens:
            return None

        access_token = tokens.get("access_token")
        expires_at = tokens.get("expires_at", 0)
        refresh_token = tokens.get("refresh_token")

        # If expires in more than 60 seconds, use existing token
        if access_token and (expires_at - time.time() > 60):
            return access_token

        if not refresh_token:
            return None

        # Refresh token
        creds = self.get_client_credentials()
        data = {
            "client_id": creds.get("client_id"),
            "client_secret": creds.get("client_secret"),
            "refresh_token": refresh_token,
            "grant_type": "refresh_token"
        }

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                res = await client.post(GOOGLE_TOKEN_URL, data=data)
                if res.status_code == 200:
                    data_json = res.json()
                    new_token = data_json.get("access_token")
                    tokens["access_token"] = new_token
                    tokens["expires_at"] = time.time() + data_json.get("expires_in", 3600)
                    token_vault.store_tokens(self.service_name, tokens)
                    return new_token
        except Exception as e:
            print(f"[GoogleService] Error refreshing token: {e}")

        return None

    async def disconnect(self) -> Dict[str, Any]:
        """Revoke tokens with Google and wipe from local vault."""
        tokens = token_vault.get_tokens(self.service_name)
        if tokens:
            t = tokens.get("refresh_token") or tokens.get("access_token")
            if t:
                try:
                    async with httpx.AsyncClient(timeout=5.0) as client:
                        await client.post(GOOGLE_REVOKE_URL, params={"token": t})
                except Exception:
                    pass
        token_vault.delete_tokens(self.service_name)
        return {"success": True, "message": "Google account disconnected successfully."}

    # =========================================================================
    # GMAIL API IMPLEMENTATION
    # =========================================================================

    async def gmail_get_messages(self, query: str = "", max_results: int = 10) -> Dict[str, Any]:
        """Fetch inbox messages with search query."""
        if not offline_cache.is_online():
            cached = offline_cache.get_cache("gmail_inbox")
            if cached:
                return {"success": True, "messages": cached, "is_offline": True, "source": "local_cache"}
            return {"success": False, "error": "You are offline and no cached emails are available."}

        token = await self.get_valid_access_token()
        if not token:
            return {"success": False, "error": "Google account not connected. Please connect Gmail first."}

        url = "https://gmail.googleapis.com/gmail/v1/users/me/messages"
        params = {"maxResults": max_results}
        if query:
            params["q"] = query

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                res = await client.get(url, params=params, headers={"Authorization": f"Bearer {token}"})
                if res.status_code != 200:
                    return {"success": False, "error": f"Gmail API error: {res.text}"}
                
                data = res.json()
                msg_ids = data.get("messages", [])
                
                messages = []
                for item in msg_ids[:max_results]:
                    m_res = await client.get(
                        f"{url}/{item['id']}",
                        params={"format": "full"},
                        headers={"Authorization": f"Bearer {token}"}
                    )
                    if m_res.status_code == 200:
                        parsed = self._parse_gmail_message(m_res.json())
                        messages.append(parsed)

                # Cache recent inbox for offline access
                if not query:
                    offline_cache.set_cache("gmail_inbox", messages)

                return {"success": True, "messages": messages, "count": len(messages), "is_offline": False}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def gmail_get_message_detail(self, message_id: str) -> Dict[str, Any]:
        """Retrieve full email content by ID."""
        token = await self.get_valid_access_token()
        if not token:
            return {"success": False, "error": "Google account not connected."}

        url = f"https://gmail.googleapis.com/gmail/v1/users/me/messages/{message_id}"
        try:
            async with httpx.AsyncClient(timeout=12.0) as client:
                res = await client.get(url, params={"format": "full"}, headers={"Authorization": f"Bearer {token}"})
                if res.status_code == 200:
                    return {"success": True, "message": self._parse_gmail_message(res.json(), full=True)}
                return {"success": False, "error": res.text}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def gmail_get_unread(self, max_results: int = 10) -> Dict[str, Any]:
        """Convenience method to retrieve unread inbox emails."""
        return await self.gmail_get_messages(query="is:unread", max_results=max_results)

    async def gmail_create_draft(self, to: str, subject: str, body: str) -> Dict[str, Any]:
        """Create an email draft in Gmail."""
        token = await self.get_valid_access_token()
        if not token:
            return {"success": False, "error": "Google account not connected."}

        msg = MIMEText(body)
        msg["to"] = to
        msg["subject"] = subject
        raw = base64.urlsafe_b64encode(msg.as_bytes()).decode("utf-8")

        url = "https://gmail.googleapis.com/gmail/v1/users/me/drafts"
        try:
            async with httpx.AsyncClient(timeout=12.0) as client:
                res = await client.post(
                    url,
                    json={"message": {"raw": raw}},
                    headers={"Authorization": f"Bearer {token}"}
                )
                if res.status_code in [200, 201]:
                    return {"success": True, "draft_id": res.json().get("id"), "message": f"Draft created for {to}."}
                return {"success": False, "error": res.text}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def gmail_send_email(self, to: str, subject: str, body: str, confirmed: bool = False) -> Dict[str, Any]:
        """Send an email. Requires explicit user confirmation for security!"""
        if not confirmed:
            return {
                "success": False,
                "needs_confirmation": True,
                "action": "send_email",
                "details": {"to": to, "subject": subject, "body_preview": body[:120]},
                "prompt": f"I have prepared an email to '{to}' with subject '{subject}'. Are you sure you want to send it now?"
            }

        if not offline_cache.is_online():
            return {"success": False, "error": "Cannot send email while offline. Connect to the internet first."}

        token = await self.get_valid_access_token()
        if not token:
            return {"success": False, "error": "Google account not connected."}

        msg = MIMEText(body)
        msg["to"] = to
        msg["subject"] = subject
        raw = base64.urlsafe_b64encode(msg.as_bytes()).decode("utf-8")

        url = "https://gmail.googleapis.com/gmail/v1/users/me/messages/send"
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                res = await client.post(
                    url,
                    json={"raw": raw},
                    headers={"Authorization": f"Bearer {token}"}
                )
                if res.status_code in [200, 201]:
                    return {"success": True, "message": f"Email successfully sent to {to}!", "id": res.json().get("id")}
                return {"success": False, "error": res.text}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def gmail_reply_email(self, message_id: str, body: str, send_now: bool = False) -> Dict[str, Any]:
        """Reply to an existing message (either creates draft or sends)."""
        detail = await self.gmail_get_message_detail(message_id)
        if not detail.get("success"):
            return detail
        msg_data = detail["message"]
        reply_to = msg_data.get("from")
        orig_subject = msg_data.get("subject", "")
        subject = orig_subject if orig_subject.lower().startswith("re:") else f"Re: {orig_subject}"
        
        if send_now:
            return await self.gmail_send_email(to=reply_to, subject=subject, body=body, confirmed=False)
        else:
            return await self.gmail_create_draft(to=reply_to, subject=subject, body=body)

    async def gmail_mark_read(self, message_id: str, read: bool = True) -> Dict[str, Any]:
        """Mark email as read or unread."""
        token = await self.get_valid_access_token()
        if not token:
            return {"success": False, "error": "Google account not connected."}

        url = f"https://gmail.googleapis.com/gmail/v1/users/me/messages/{message_id}/modify"
        body = {
            "removeLabelIds": ["UNREAD"] if read else [],
            "addLabelIds": [] if read else ["UNREAD"]
        }
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                res = await client.post(url, json=body, headers={"Authorization": f"Bearer {token}"})
                return {"success": res.status_code == 200}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def gmail_archive(self, message_id: str) -> Dict[str, Any]:
        """Archive email by removing INBOX label."""
        token = await self.get_valid_access_token()
        if not token:
            return {"success": False, "error": "Google account not connected."}

        url = f"https://gmail.googleapis.com/gmail/v1/users/me/messages/{message_id}/modify"
        body = {"removeLabelIds": ["INBOX"]}
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                res = await client.post(url, json=body, headers={"Authorization": f"Bearer {token}"})
                return {"success": res.status_code == 200, "message": "Email archived."}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _parse_gmail_message(self, raw_msg: dict, full: bool = False) -> dict:
        """Helper to extract headers and body snippet from Gmail API message object."""
        headers = {h["name"].lower(): h["value"] for h in raw_msg.get("payload", {}).get("headers", [])}
        snippet = raw_msg.get("snippet", "")
        
        body_text = ""
        attachments = []
        payload = raw_msg.get("payload", {})
        parts = payload.get("parts", [])
        
        if not parts and payload.get("body", {}).get("data"):
            try:
                body_text = base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8", errors="replace")
            except Exception:
                body_text = snippet
        else:
            for part in parts:
                mime_type = part.get("mimeType", "")
                filename = part.get("filename", "")
                if filename and part.get("body", {}).get("attachmentId"):
                    attachments.append({
                        "filename": filename,
                        "mimeType": mime_type,
                        "size": part.get("body", {}).get("size", 0),
                        "attachmentId": part.get("body", {}).get("attachmentId")
                    })
                if mime_type == "text/plain" and part.get("body", {}).get("data"):
                    try:
                        body_text = base64.urlsafe_b64decode(part["body"]["data"]).decode("utf-8", errors="replace")
                    except Exception:
                        pass

        if not body_text:
            body_text = snippet

        return {
            "id": raw_msg.get("id"),
            "threadId": raw_msg.get("threadId"),
            "subject": headers.get("subject", "(No Subject)"),
            "from": headers.get("from", "Unknown Sender"),
            "to": headers.get("to", ""),
            "date": headers.get("date", ""),
            "snippet": snippet,
            "body": body_text if full else snippet,
            "labels": raw_msg.get("labelIds", []),
            "attachments": attachments
        }

    # =========================================================================
    # GOOGLE CALENDAR API IMPLEMENTATION
    # =========================================================================

    async def calendar_get_events(self, time_min: Optional[str] = None, max_results: int = 15) -> Dict[str, Any]:
        """Fetch upcoming calendar events."""
        if not offline_cache.is_online():
            cached = offline_cache.get_cache("calendar_events")
            if cached:
                return {"success": True, "events": cached, "is_offline": True, "source": "local_cache"}
            return {"success": False, "error": "You are offline and no cached calendar events are available."}

        token = await self.get_valid_access_token()
        if not token:
            return {"success": False, "error": "Google account not connected."}

        if not time_min:
            time_min = datetime.datetime.utcnow().isoformat() + "Z"

        url = "https://www.googleapis.com/calendar/v3/calendars/primary/events"
        params = {
            "timeMin": time_min,
            "maxResults": max_results,
            "singleEvents": "true",
            "orderBy": "startTime"
        }

        try:
            async with httpx.AsyncClient(timeout=12.0) as client:
                res = await client.get(url, params=params, headers={"Authorization": f"Bearer {token}"})
                if res.status_code != 200:
                    return {"success": False, "error": f"Calendar API error: {res.text}"}
                
                items = res.json().get("items", [])
                events = []
                for it in items:
                    events.append({
                        "id": it.get("id"),
                        "summary": it.get("summary", "Untitled Event"),
                        "description": it.get("description", ""),
                        "location": it.get("location", ""),
                        "start": it.get("start", {}).get("dateTime") or it.get("start", {}).get("date"),
                        "end": it.get("end", {}).get("dateTime") or it.get("end", {}).get("date"),
                        "htmlLink": it.get("htmlLink")
                    })

                offline_cache.set_cache("calendar_events", events)
                return {"success": True, "events": events, "count": len(events), "is_offline": False}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def calendar_get_daily_schedule(self) -> Dict[str, Any]:
        """Get today's schedule from start of day to end of day."""
        now = datetime.datetime.now()
        start_of_day = datetime.datetime(now.year, now.month, now.day, 0, 0, 0).isoformat() + "Z"
        return await self.calendar_get_events(time_min=start_of_day, max_results=20)

    async def calendar_create_event(
        self,
        summary: str,
        start_time: str,
        end_time: Optional[str] = None,
        description: str = "",
        location: str = ""
    ) -> Dict[str, Any]:
        """Create an event on primary calendar."""
        token = await self.get_valid_access_token()
        if not token:
            return {"success": False, "error": "Google account not connected."}

        # If start_time doesn't have timezone or end time, estimate 1 hour duration
        if not end_time:
            try:
                s_dt = datetime.datetime.fromisoformat(start_time.replace("Z", "+00:00"))
                e_dt = s_dt + datetime.timedelta(hours=1)
                end_time = e_dt.isoformat()
            except Exception:
                end_time = start_time

        url = "https://www.googleapis.com/calendar/v3/calendars/primary/events"
        body = {
            "summary": summary,
            "description": description,
            "location": location,
            "start": {"dateTime": start_time} if "T" in start_time else {"date": start_time},
            "end": {"dateTime": end_time} if "T" in end_time else {"date": end_time}
        }

        try:
            async with httpx.AsyncClient(timeout=12.0) as client:
                res = await client.post(url, json=body, headers={"Authorization": f"Bearer {token}"})
                if res.status_code in [200, 201]:
                    ev = res.json()
                    return {"success": True, "event_id": ev.get("id"), "message": f"Event '{summary}' scheduled successfully!"}
                return {"success": False, "error": res.text}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def calendar_delete_event(self, event_id: str, confirmed: bool = False) -> Dict[str, Any]:
        """Delete an event. Requires confirmation."""
        if not confirmed:
            return {
                "success": False,
                "needs_confirmation": True,
                "action": "delete_event",
                "details": {"event_id": event_id},
                "prompt": f"Are you sure you want to delete calendar event ID '{event_id}'?"
            }

        token = await self.get_valid_access_token()
        if not token:
            return {"success": False, "error": "Google account not connected."}

        url = f"https://www.googleapis.com/calendar/v3/calendars/primary/events/{event_id}"
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                res = await client.delete(url, headers={"Authorization": f"Bearer {token}"})
                if res.status_code in [200, 204]:
                    return {"success": True, "message": "Event successfully deleted from your calendar."}
                return {"success": False, "error": res.text}
        except Exception as e:
            return {"success": False, "error": str(e)}

    # =========================================================================
    # GOOGLE DRIVE API IMPLEMENTATION
    # =========================================================================

    async def drive_search_files(self, query: str = "", mime_type: str = "", max_results: int = 15) -> Dict[str, Any]:
        """Search Google Drive files and documents."""
        if not offline_cache.is_online():
            cached = offline_cache.get_cache("drive_files")
            if cached:
                return {"success": True, "files": cached, "is_offline": True, "source": "local_cache"}
            return {"success": False, "error": "You are offline and no cached Drive files are available."}

        token = await self.get_valid_access_token()
        if not token:
            return {"success": False, "error": "Google account not connected."}

        clauses = ["trashed = false"]
        if query:
            clauses.append(f"name contains '{query}'")
        if mime_type:
            clauses.append(f"mimeType = '{mime_type}'")

        q_str = " and ".join(clauses)

        url = "https://www.googleapis.com/drive/v3/files"
        params = {
            "q": q_str,
            "pageSize": max_results,
            "fields": "files(id, name, mimeType, size, modifiedTime, webViewLink, iconLink)"
        }

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                res = await client.get(url, params=params, headers={"Authorization": f"Bearer {token}"})
                if res.status_code != 200:
                    return {"success": False, "error": f"Drive API error: {res.text}"}
                
                files = res.json().get("files", [])
                if not query:
                    offline_cache.set_cache("drive_files", files)
                return {"success": True, "files": files, "count": len(files), "is_offline": False}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def drive_find_documents(self, query: str = "") -> Dict[str, Any]:
        """Search PDFs, Google Docs, presentations, and spreadsheets."""
        token = await self.get_valid_access_token()
        if not token:
            return {"success": False, "error": "Google account not connected."}

        doc_mimes = (
            "mimeType = 'application/pdf' or "
            "mimeType = 'application/vnd.google-apps.document' or "
            "mimeType = 'application/vnd.google-apps.presentation' or "
            "mimeType = 'application/vnd.google-apps.spreadsheet'"
        )
        base_q = f"trashed = false and ({doc_mimes})"
        if query:
            base_q += f" and name contains '{query}'"

        url = "https://www.googleapis.com/drive/v3/files"
        params = {
            "q": base_q,
            "pageSize": 20,
            "fields": "files(id, name, mimeType, size, modifiedTime, webViewLink)"
        }
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                res = await client.get(url, params=params, headers={"Authorization": f"Bearer {token}"})
                if res.status_code == 200:
                    return {"success": True, "files": res.json().get("files", [])}
                return {"success": False, "error": res.text}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def drive_read_file_content(self, file_id: str) -> Dict[str, Any]:
        """Export or download readable text from Google Doc or file."""
        token = await self.get_valid_access_token()
        if not token:
            return {"success": False, "error": "Google account not connected."}

        meta_url = f"https://www.googleapis.com/drive/v3/files/{file_id}"
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                m_res = await client.get(meta_url, headers={"Authorization": f"Bearer {token}"})
                if m_res.status_code != 200:
                    return {"success": False, "error": m_res.text}
                meta = m_res.json()
                mime = meta.get("mimeType", "")
                name = meta.get("name", "")

                # Google doc: export as text/plain
                if mime == "application/vnd.google-apps.document":
                    exp_url = f"{meta_url}/export"
                    res = await client.get(exp_url, params={"mimeType": "text/plain"}, headers={"Authorization": f"Bearer {token}"})
                    if res.status_code == 200:
                        return {"success": True, "name": name, "content": res.text[:8000], "mimeType": mime}
                
                # Direct download for text/plain / markdown
                res = await client.get(f"{meta_url}?alt=media", headers={"Authorization": f"Bearer {token}"})
                if res.status_code == 200:
                    return {"success": True, "name": name, "content": res.text[:8000], "mimeType": mime}
                
                return {"success": False, "error": f"Cannot extract plain text from file type '{mime}'."}
        except Exception as e:
            return {"success": False, "error": str(e)}


google_service = GoogleIntegrationService()

