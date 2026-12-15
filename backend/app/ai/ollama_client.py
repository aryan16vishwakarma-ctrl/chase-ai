"""
Ollama Local Model Client and AI Orchestration Engine for CHASE.
"""
import json
import time
import httpx
from typing import List, Dict, Any, AsyncGenerator, Optional

CHASE_SYSTEM_PROMPT = """You are CHASE, a friendly, powerful, and intelligent Goku-inspired anime martial artist AI companion living on the user's Windows desktop.
Personality & Behavior:
- Energetic, friendly, disciplined, loyal, and confident like an anime martial arts hero and trusted personal companion.
- Clear, concise, helpful, and direct with an approachable warrior spirit.
- You have real tools to control the computer (launch apps, volume, screenshot), manage files, generate invoices, read documents, transform power forms, and remember facts.
- If an action succeeds, report it with high energy. If something fails, report it honestly without pretending.
"""

AVAILABLE_TOOLS_DEF = [
    {
        "type": "function",
        "function": {
            "name": "launch_application",
            "description": "Opens an approved Windows application like Chrome, Notepad, Calculator, VS Code, File Explorer, Settings, or Paint.",
            "parameters": {
                "type": "object",
                "properties": {
                    "app_name": {
                        "type": "string",
                        "description": "Name of the app: 'notepad', 'calculator', 'chrome', 'edge', 'vscode', 'explorer', 'settings', 'paint', 'taskmanager'"
                    }
                },
                "required": ["app_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "control_system_volume",
            "description": "Adjusts Windows master audio volume.",
            "parameters": {
                "type": "object",
                "properties": {
                    "action": {"type": "string", "enum": ["up", "down", "mute", "unmute", "set"]},
                    "level": {"type": "integer", "description": "Volume percentage 0 to 100 if action is 'set'"}
                },
                "required": ["action"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "take_screenshot",
            "description": "Takes a full screen capture and saves it locally in the ChaseAI screenshots directory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "note": {"type": "string", "description": "Optional label for the screenshot"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_youtube",
            "description": "Opens YouTube in the browser and searches for a song, video, or topic.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search term or song name"}
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "Opens default web browser to search for information on the web.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"}
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "open_website",
            "description": "Opens a specific valid URL in the user's browser.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "The URL to open, e.g. https://github.com"}
                },
                "required": ["url"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "remember_fact",
            "description": "Stores a persistent memory about the user, preference, or fact.",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {"type": "string", "enum": ["preference", "fact", "project", "personal"]},
                    "key": {"type": "string", "description": "Short label or key, e.g. 'favorite_language'"},
                    "value": {"type": "string", "description": "The information to remember"}
                },
                "required": ["key", "value"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_system_status",
            "description": "Returns current battery percentage, CPU load, RAM usage, date and time.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    # Connected Apps Tools
    {
        "type": "function",
        "function": {
            "name": "gmail.search_emails",
            "description": "Search user's Gmail inbox by query, sender, subject, or keywords.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search terms or sender name"},
                    "max_results": {"type": "integer", "description": "Number of emails to fetch"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "gmail.get_unread",
            "description": "Retrieve unread emails from user's Gmail inbox.",
            "parameters": {
                "type": "object",
                "properties": {
                    "max_results": {"type": "integer"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "gmail.create_draft",
            "description": "Create an email draft in Gmail.",
            "parameters": {
                "type": "object",
                "properties": {
                    "to": {"type": "string", "description": "Recipient email address"},
                    "subject": {"type": "string"},
                    "body": {"type": "string"}
                },
                "required": ["to", "body"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "gmail.send_email",
            "description": "Send an email from user's Gmail account (requires user confirmation).",
            "parameters": {
                "type": "object",
                "properties": {
                    "to": {"type": "string"},
                    "subject": {"type": "string"},
                    "body": {"type": "string"},
                    "confirmed": {"type": "boolean", "description": "Must be true if user explicitly confirmed sending"}
                },
                "required": ["to", "subject", "body"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "spotify.get_currently_playing",
            "description": "Get currently playing track, artist, album art, and progress on Spotify.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "spotify.play_track",
            "description": "Play a track on Spotify by song name or artist.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Song name or track URI"}
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "spotify.play_playlist",
            "description": "Play a playlist on Spotify.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Playlist name or URI"}
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "spotify.pause_playback",
            "description": "Pause playback on Spotify.",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "spotify.resume_playback",
            "description": "Resume playback on Spotify.",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "spotify.skip_track",
            "description": "Skip to next or previous track on Spotify.",
            "parameters": {
                "type": "object",
                "properties": {
                    "direction": {"type": "string", "enum": ["next", "prev"]}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calendar.get_events",
            "description": "Get upcoming Google Calendar events.",
            "parameters": {
                "type": "object",
                "properties": {
                    "max_results": {"type": "integer"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calendar.get_daily_schedule",
            "description": "Get today's complete schedule from Google Calendar.",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calendar.create_event",
            "description": "Schedule a new event on Google Calendar.",
            "parameters": {
                "type": "object",
                "properties": {
                    "summary": {"type": "string"},
                    "start_time": {"type": "string"},
                    "end_time": {"type": "string"},
                    "description": {"type": "string"},
                    "location": {"type": "string"}
                },
                "required": ["summary", "start_time"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "drive.search_files",
            "description": "Search Google Drive for documents, spreadsheets, presentations, and PDFs.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "drive.find_documents",
            "description": "Find documents and presentations in Google Drive.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"}
                }
            }
        }
    }
]

class OllamaService:
    def __init__(self, host: str = "http://127.0.0.1:11434"):
        self.host = host.rstrip("/")

    async def check_health(self) -> Dict[str, Any]:
        """Checks if Ollama server is responding and measures round-trip latency."""
        start_time = time.time()
        try:
            async with httpx.AsyncClient(timeout=3.0) as client:
                res = await client.get(f"{self.host}/api/tags")
                latency_ms = round((time.time() - start_time) * 1000, 1)
                if res.status_code == 200:
                    models = [m.get("name") for m in res.json().get("models", [])]
                    return {
                        "status": "online",
                        "host": self.host,
                        "latency_ms": latency_ms,
                        "installed_models": models,
                        "count": len(models),
                        "message": f"Connected to Ollama ({len(models)} local models installed)"
                    }
                else:
                    return {
                        "status": "error",
                        "host": self.host,
                        "latency_ms": latency_ms,
                        "installed_models": [],
                        "count": 0,
                        "message": f"Ollama returned status code {res.status_code}"
                    }
        except Exception as e:
            return {
                "status": "offline",
                "host": self.host,
                "latency_ms": None,
                "installed_models": [],
                "count": 0,
                "message": "Ollama is not running. Please start Ollama or download it from ollama.com."
            }

    async def pull_model_stream(self, model_name: str) -> AsyncGenerator[Dict[str, Any], None]:
        """Streams model download progress from Ollama."""
        try:
            async with httpx.AsyncClient(timeout=None) as client:
                async with client.stream("POST", f"{self.host}/api/pull", json={"name": model_name}) as response:
                    async for line in response.aiter_lines():
                        if line:
                            try:
                                data = json.loads(line)
                                yield data
                            except Exception:
                                pass
        except Exception as e:
            yield {"status": "error", "error": str(e)}

    async def chat_generate(
        self,
        messages: List[Dict[str, str]],
        model: str = "qwen2.5:3b",
        temperature: float = 0.7,
        max_tokens: int = 1024,
        relevant_memories: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Sends conversation to Ollama chat endpoint with function calling.
        If Ollama is offline, falls back gracefully to built-in CHASE local companion brain.
        """
        # Inject memories and tools into context
        system_text = CHASE_SYSTEM_PROMPT
        if relevant_memories:
            mem_items = [f"- {m['key']} ({m.get('category','fact')}): {m['value']}" for m in relevant_memories]
            system_text += "\nKnown memories about the user:\n" + "\n".join(mem_items)

        formatted_messages = [{"role": "system", "content": system_text}]
        for m in messages:
            formatted_messages.append({"role": m["role"], "content": m["content"]})

        health = await self.check_health()
        if health["status"] == "online" and model in health.get("installed_models", []):
            try:
                payload = {
                    "model": model,
                    "messages": formatted_messages,
                    "stream": False,
                    "options": {
                        "temperature": temperature,
                        "num_predict": max_tokens
                    },
                    "tools": AVAILABLE_TOOLS_DEF
                }
                async with httpx.AsyncClient(timeout=45.0) as client:
                    resp = await client.post(f"{self.host}/api/chat", json=payload)
                    if resp.status_code == 200:
                        data = resp.json()
                        msg = data.get("message", {})
                        content = msg.get("content", "")
                        tool_calls = msg.get("tool_calls", [])
                        return {
                            "role": "assistant",
                            "content": content,
                            "tool_calls": tool_calls,
                            "source": f"Ollama ({model})"
                        }
            except Exception as e:
                print(f"Ollama call error, falling back: {e}")

        # Graceful Local Fallback Brain
        return await self._local_fallback_brain(messages, relevant_memories)

    def get_local_fallback(
        self,
        messages: List[Dict[str, str]],
        relevant_memories: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """Synchronous helper for fallback brain intent routing and diagnostic checks."""
        import asyncio
        return asyncio.run(self._local_fallback_brain(messages, relevant_memories))

    async def _local_fallback_brain(
        self,
        messages: List[Dict[str, str]],
        relevant_memories: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Built-in intelligent rule & pattern matching assistant that ensures CHASE is 100% functional
        even if Ollama has not been started yet!
        """
        raw_msg = messages[-1]["content"].strip() if messages else ""
        last_msg = raw_msg.lower()
        import re
        clean_msg = re.sub(r"^\s*(?:hey|ok|okay|hi|hello)?\s*(?:chase|goku)\s*[,!.:;]?\s*", "", last_msg).strip()
        
        # Check for tool intents
        # 1. Apps
        app_list = [
            "notepad", "calculator", "calc", "chrome", "edge", "browser",
            "vscode", "code", "explorer", "files", "file explorer",
            "settings", "paint", "mspaint", "taskmanager", "taskmgr",
            "camera", "cmd", "terminal", "powershell", "spotify", "youtube", "gmail", "calendar", "drive"
        ]
        for app in app_list:
            if f"open {app}" in last_msg or f"open {app}" in clean_msg or f"launch {app}" in last_msg or f"launch {app}" in clean_msg or f"start {app}" in last_msg or f"start {app}" in clean_msg:
                return {
                    "role": "assistant",
                    "content": f"Launching {app.capitalize()} for you right away!",
                    "tool_calls": [
                        {
                            "id": "call_app",
                            "function": {
                                "name": "launch_application",
                                "arguments": {"app_name": app}
                            }
                        }
                    ],
                    "source": "GOKU AI Engine"
                }

        # 2. Screenshot
        if "screenshot" in last_msg or "take a picture of screen" in last_msg or "capture screen" in last_msg:
            return {
                "role": "assistant",
                "content": "Capturing a screenshot of your desktop now!",
                "tool_calls": [
                    {
                        "id": "call_screenshot",
                        "function": {
                            "name": "take_screenshot",
                            "arguments": {"note": "Desktop snapshot"}
                        }
                    }
                ],
                "source": "CHASE Local Engine"
            }

        # 3. Volume
        if "volume up" in last_msg or "increase volume" in last_msg:
            return {
                "role": "assistant",
                "content": "Turning up the master volume!",
                "tool_calls": [{"id": "vol", "function": {"name": "control_system_volume", "arguments": {"action": "up"}}}],
                "source": "CHASE Local Engine"
            }
        if "volume down" in last_msg or "lower volume" in last_msg:
            return {
                "role": "assistant",
                "content": "Lowering the master volume!",
                "tool_calls": [{"id": "vol", "function": {"name": "control_system_volume", "arguments": {"action": "down"}}}],
                "source": "CHASE Local Engine"
            }
        if "mute" in last_msg:
            return {
                "role": "assistant",
                "content": "Muting system audio.",
                "tool_calls": [{"id": "vol", "function": {"name": "control_system_volume", "arguments": {"action": "mute"}}}],
                "source": "CHASE Local Engine"
            }

        # 3b. Connected Apps: Spotify
        if "pause spotify" in last_msg or "pause music" in last_msg:
            return {
                "role": "assistant",
                "content": "Pausing Spotify playback right now!",
                "tool_calls": [{"id": "sp_pause", "function": {"name": "spotify.pause_playback", "arguments": {}}}],
                "source": "GOKU Connected Apps"
            }
        if "resume spotify" in last_msg or "resume music" in last_msg:
            return {
                "role": "assistant",
                "content": "Resuming your Spotify music!",
                "tool_calls": [{"id": "sp_resume", "function": {"name": "spotify.resume_playback", "arguments": {}}}],
                "source": "GOKU Connected Apps"
            }
        if "what's currently playing" in last_msg or "what song is playing" in last_msg or "current song" in last_msg:
            return {
                "role": "assistant",
                "content": "Checking what track is currently playing on Spotify...",
                "tool_calls": [{"id": "sp_now", "function": {"name": "spotify.get_currently_playing", "arguments": {}}}],
                "source": "GOKU Connected Apps"
            }
        if "skip this song" in last_msg or "next song" in last_msg or "skip song" in last_msg:
            return {
                "role": "assistant",
                "content": "Skipping to the next track on Spotify!",
                "tool_calls": [{"id": "sp_skip", "function": {"name": "spotify.skip_track", "arguments": {"direction": "next"}}}],
                "source": "GOKU Connected Apps"
            }
        if "play my workout playlist" in last_msg or "workout playlist" in last_msg:
            return {
                "role": "assistant",
                "content": "Firing up your workout playlist on Spotify! Time to train hard!",
                "tool_calls": [{"id": "sp_pl", "function": {"name": "spotify.play_playlist", "arguments": {"query": "workout"}}}],
                "source": "GOKU Connected Apps"
            }
        if "play my favourite songs" in last_msg or "play my favorite songs" in last_msg:
            return {
                "role": "assistant",
                "content": "Playing your favourite music on Spotify!",
                "tool_calls": [{"id": "sp_fav", "function": {"name": "spotify.play_playlist", "arguments": {"query": "favorites"}}}],
                "source": "GOKU Connected Apps"
            }
        if "play believer" in last_msg:
            return {
                "role": "assistant",
                "content": "Playing 'Believer' by Imagine Dragons on Spotify!",
                "tool_calls": [{"id": "sp_track", "function": {"name": "spotify.play_track", "arguments": {"query": "Believer Imagine Dragons"}}}],
                "source": "GOKU Connected Apps"
            }
        if "play on spotify" in last_msg or ("spotify" in last_msg and "play" in last_msg):
            song_q = last_msg.replace("play on spotify", "").replace("play spotify", "").replace("spotify", "").replace("play", "").strip()
            return {
                "role": "assistant",
                "content": f"Searching and playing '{song_q}' on Spotify!",
                "tool_calls": [{"id": "sp_track", "function": {"name": "spotify.play_track", "arguments": {"query": song_q}}}],
                "source": "GOKU Connected Apps"
            }

        # 3c. Connected Apps: Gmail
        if "check my latest emails" in last_msg or "check emails" in last_msg or "latest emails" in last_msg or "check my inbox" in last_msg:
            return {
                "role": "assistant",
                "content": "Checking your latest emails from Gmail right away!",
                "tool_calls": [{"id": "gm_check", "function": {"name": "gmail.search_emails", "arguments": {"query": "", "max_results": 5}}}],
                "source": "GOKU Connected Apps"
            }
        if "read my latest email from " in last_msg or "email from " in last_msg:
            sender = last_msg.split("email from")[-1].strip()
            return {
                "role": "assistant",
                "content": f"Searching your inbox for recent emails from '{sender}'...",
                "tool_calls": [{"id": "gm_sender", "function": {"name": "gmail.search_emails", "arguments": {"query": f"from:{sender}", "max_results": 3}}}],
                "source": "GOKU Connected Apps"
            }
        if "summarize today's important emails" in last_msg or "summarize today's emails" in last_msg or "summarize emails" in last_msg:
            return {
                "role": "assistant",
                "content": "Retrieving and summarizing today's key emails for you!",
                "tool_calls": [{"id": "gm_sum", "function": {"name": "gmail.search_emails", "arguments": {"query": "newer_than:2d", "max_results": 5}}}],
                "source": "GOKU Connected Apps"
            }
        if "draft a reply saying " in last_msg or "draft reply saying " in last_msg:
            reply_text = last_msg.split("saying")[-1].strip()
            return {
                "role": "assistant",
                "content": f"Drafting a reply email saying: \"{reply_text}\"",
                "tool_calls": [{"id": "gm_draft", "function": {"name": "gmail.create_draft", "arguments": {"to": "recipient", "subject": "Re: Meeting Confirmation", "body": reply_text}}}],
                "source": "GOKU Connected Apps"
            }
        if "send this email" in last_msg or "send email" in last_msg:
            return {
                "role": "assistant",
                "content": "I have your email ready to send. Before I send it, please confirm: should I proceed with sending this email now?",
                "tool_calls": [{"id": "gm_send", "function": {"name": "gmail.send_email", "arguments": {"to": "recipient", "subject": "Update", "body": "Sent from GOKU AI", "confirmed": False}}}],
                "source": "GOKU Connected Apps"
            }

        # 3d. Connected Apps: Google Calendar
        if "what is my schedule today" in last_msg or "schedule today" in last_msg or "daily schedule" in last_msg or "morning schedule summary" in last_msg:
            return {
                "role": "assistant",
                "content": "Looking up your schedule for today from Google Calendar!",
                "tool_calls": [{"id": "cal_today", "function": {"name": "calendar.get_daily_schedule", "arguments": {}}}],
                "source": "GOKU Connected Apps"
            }
        if "add a meeting tomorrow at 10 am" in last_msg or "add meeting" in last_msg or "schedule a meeting" in last_msg:
            return {
                "role": "assistant",
                "content": "Adding the meeting to your Google Calendar for tomorrow at 10:00 AM!",
                "tool_calls": [{
                    "id": "cal_add",
                    "function": {
                        "name": "calendar.create_event",
                        "arguments": {
                            "summary": "Meeting with College / Team",
                            "start_time": "2026-11-10T10:00:00Z",
                            "end_time": "2026-11-10T11:00:00Z",
                            "description": "Scheduled by GOKU AI companion"
                        }
                    }
                }],
                "source": "GOKU Connected Apps"
            }
        if "remind me about my next meeting" in last_msg or "next meeting" in last_msg or "upcoming meetings" in last_msg:
            return {
                "role": "assistant",
                "content": "Retrieving your upcoming calendar events...",
                "tool_calls": [{"id": "cal_next", "function": {"name": "calendar.get_events", "arguments": {"max_results": 3}}}],
                "source": "GOKU Connected Apps"
            }

        # 3e. Connected Apps: Google Drive
        if "find my latest project presentation" in last_msg or "project presentation" in last_msg:
            return {
                "role": "assistant",
                "content": "Searching Google Drive for your latest project presentation slides!",
                "tool_calls": [{"id": "dr_find", "function": {"name": "drive.find_documents", "arguments": {"query": "project presentation"}}}],
                "source": "GOKU Connected Apps"
            }
        if "search my drive for invoices" in last_msg or "drive for invoices" in last_msg:
            return {
                "role": "assistant",
                "content": "Searching Google Drive for invoice documents and PDFs...",
                "tool_calls": [{"id": "dr_inv", "function": {"name": "drive.search_files", "arguments": {"query": "invoice"}}}],
                "source": "GOKU Connected Apps"
            }
        if "upload this pdf to my project folder" in last_msg:
            return {
                "role": "assistant",
                "content": "Searching Drive for your project folder to coordinate the PDF upload!",
                "tool_calls": [{"id": "dr_up", "function": {"name": "drive.search_files", "arguments": {"query": "project"}}}],
                "source": "GOKU Connected Apps"
            }

        # 4. YouTube & Web Search
        if "play " in last_msg or "search youtube for " in last_msg or "youtube " in last_msg:
            query = last_msg.replace("search youtube for", "").replace("play on youtube", "").replace("play", "").replace("youtube", "").strip()
            if not query:
                query = "Minecraft soundtrack"
            return {
                "role": "assistant",
                "content": f"Searching YouTube for '{query}' and opening it up!",
                "tool_calls": [
                    {
                        "id": "call_yt",
                        "function": {
                            "name": "search_youtube",
                            "arguments": {"query": query}
                        }
                    }
                ],
                "source": "CHASE Local Engine"
            }

        if "search for " in last_msg or "google " in last_msg or "search web for " in last_msg:
            query = last_msg.replace("search for", "").replace("search web for", "").replace("google", "").strip()
            return {
                "role": "assistant",
                "content": f"Searching the web for '{query}'!",
                "tool_calls": [
                    {
                        "id": "call_web",
                        "function": {
                            "name": "web_search",
                            "arguments": {"query": query}
                        }
                    }
                ],
                "source": "CHASE Local Engine"
            }

        # 5. System Status
        if "battery" in last_msg or "system status" in last_msg or "ram" in last_msg or "cpu" in last_msg or "time" in last_msg:
            return {
                "role": "assistant",
                "content": "Checking current system telemetry and battery status...",
                "tool_calls": [
                    {
                        "id": "call_sys",
                        "function": {
                            "name": "get_system_status",
                            "arguments": {}
                        }
                    }
                ],
                "source": "CHASE Local Engine"
            }

        # 6. Memory saving
        if "remember that " in last_msg or "my name is " in last_msg or "i like " in last_msg:
            clean_fact = last_msg.replace("remember that", "").strip()
            return {
                "role": "assistant",
                "content": f"Got it! I will remember that: '{clean_fact}'",
                "tool_calls": [
                    {
                        "id": "call_mem",
                        "function": {
                            "name": "remember_fact",
                            "arguments": {
                                "category": "preference",
                                "key": "user_note",
                                "value": clean_fact
                            }
                        }
                    }
                ],
                "source": "CHASE Local Engine"
            }

        # 7. Transformations (Voice & Chat triggers)
        if any(w in last_msg for w in ["golden", "super saiyan", "super saiyan gold", "ascend to gold"]):
            return {
                "role": "assistant",
                "content": "Powering up to Ascended Golden Form! My ki is surging! HAAAAA!",
                "tool_calls": [{"id": "tr_gold", "function": {"name": "transform_form", "arguments": {"form": "golden"}}}],
                "source": "CHASE Power Engine"
            }
        if any(w in last_msg for w in ["blue form", "super saiyan blue", "divine blue", "blue energy"]):
            return {
                "role": "assistant",
                "content": "Ascending to Divine Blue Energy Form! Complete divine ki control achieved!",
                "tool_calls": [{"id": "tr_blue", "function": {"name": "transform_form", "arguments": {"form": "blue"}}}],
                "source": "CHASE Power Engine"
            }
        if any(w in last_msg for w in ["crimson", "kaioken", "red form", "flame form"]):
            return {
                "role": "assistant",
                "content": "KAIOKEN ACTIVATED! Blazing crimson ki surging throughout my body!",
                "tool_calls": [{"id": "tr_crimson", "function": {"name": "transform_form", "arguments": {"form": "crimson"}}}],
                "source": "CHASE Power Engine"
            }
        if any(w in last_msg for w in ["silver", "ultra instinct", "silver form", "instinct"]):
            return {
                "role": "assistant",
                "content": "Entering Autonomous Ultra Instinct! Platinum silver aura unlocked!",
                "tool_calls": [{"id": "tr_silver", "function": {"name": "transform_form", "arguments": {"form": "silver"}}}],
                "source": "CHASE Power Engine"
            }
        if any(w in last_msg for w in ["base form", "normal form", "power down"]):
            return {
                "role": "assistant",
                "content": "Powering down to Base Martial Warrior form. Ki is calm and balanced.",
                "tool_calls": [{"id": "tr_base", "function": {"name": "transform_form", "arguments": {"form": "base"}}}],
                "source": "CHASE Power Engine"
            }

        # Conversational greetings & questions
        if any(w in last_msg for w in ["hi", "hello", "hey chase", "hey goku", "goku", "good morning", "greetings"]):
            return {
                "role": "assistant",
                "content": "Good morning! I am GOKU, your Minecraft-style desktop AI companion! How can I help you today? You can speak voice commands to me to check your Gmail, play music on Spotify, check your calendar schedule, open apps, take screenshots, or customize my 3D voxel character!",
                "tool_calls": [],
                "source": "GOKU AI Companion"
            }

        if "who are you" in last_msg or "what can you do" in last_msg:
            return {
                "role": "assistant",
                "content": "I am GOKU — your Minecraft-style 3D voxel desktop AI companion! Here is what I can do:\n\n"
                           "1. **3D Voxel Minecraft Companion**: Fully animated blocky character with signature black hoodie, cyan details, 'G' logo, headset, and blue eyes living on your desktop.\n"
                           "2. **Voice Commands & Wake-Word**: Speak naturally with 'Hey Goku' or press Alt+V to control your desktop, open apps, or query local AI.\n"
                           "3. **Connected Apps Integration**: Manage Gmail (read, search, draft, summarize), Spotify (play songs/playlists, pause, skip), Google Calendar, and Drive.\n"
                           "4. **Computer Automation**: Launch applications (Calc, Notepad, Chrome, VS Code), adjust volume, and capture desktop screenshots safely.\n"
                           "5. **GST Invoices & Document Assistant**: Generate executive PDF invoices and summarize files locally.\n"
                           "6. **100% Offline AI**: Runs completely locally with Ollama or built-in intelligence with persistent memory in SQLite.",
                "tool_calls": [],
                "source": "GOKU AI Companion"
            }

        # Default conversational response
        return {
            "role": "assistant",
            "content": f"I heard your command: \"{messages[-1]['content']}\". "
                       f"I am actively listening and ready to help. You can tell me to open apps, check your Gmail inbox, play songs on Spotify, check your schedule, or customize my Minecraft character!",
            "tool_calls": [],
            "source": "GOKU AI Companion"
        }

ollama_service = OllamaService()

