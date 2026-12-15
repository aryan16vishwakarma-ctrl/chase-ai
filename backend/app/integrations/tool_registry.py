"""
Connected Apps Tool Registry & Execution Dispatcher for GOKU.
Provides unified dispatch, argument validation, and security confirmation prompts.
"""
from typing import Dict, Any, Callable
from .google_service import google_service
from .spotify_service import spotify_service

class ConnectedAppsToolRegistry:
    def __init__(self):
        self._handlers: Dict[str, Callable] = {}
        self._register_default_tools()

    def register(self, name: str, handler: Callable):
        self._handlers[name] = handler

    def _register_default_tools(self):
        # Gmail
        self.register("gmail.search_emails", self._handle_gmail_search)
        self.register("gmail.read_email", self._handle_gmail_read)
        self.register("gmail.get_unread", self._handle_gmail_unread)
        self.register("gmail.create_draft", self._handle_gmail_draft)
        self.register("gmail.send_email", self._handle_gmail_send)
        self.register("gmail.reply_email", self._handle_gmail_reply)
        self.register("gmail.mark_read", self._handle_gmail_mark_read)
        self.register("gmail.archive_email", self._handle_gmail_archive)

        # Spotify
        self.register("spotify.get_currently_playing", self._handle_spotify_now_playing)
        self.register("spotify.search_tracks", self._handle_spotify_search_tracks)
        self.register("spotify.search_playlists", self._handle_spotify_search_playlists)
        self.register("spotify.play_track", self._handle_spotify_play_track)
        self.register("spotify.play_playlist", self._handle_spotify_play_playlist)
        self.register("spotify.pause_playback", self._handle_spotify_pause)
        self.register("spotify.resume_playback", self._handle_spotify_resume)
        self.register("spotify.skip_track", self._handle_spotify_skip)
        self.register("spotify.set_volume", self._handle_spotify_volume)
        self.register("spotify.get_recently_played", self._handle_spotify_recently_played)
        self.register("spotify.get_devices", self._handle_spotify_devices)

        # Calendar
        self.register("calendar.get_events", self._handle_calendar_get_events)
        self.register("calendar.get_daily_schedule", self._handle_calendar_daily_schedule)
        self.register("calendar.create_event", self._handle_calendar_create_event)
        self.register("calendar.delete_event", self._handle_calendar_delete_event)

        # Drive
        self.register("drive.search_files", self._handle_drive_search)
        self.register("drive.find_documents", self._handle_drive_find_docs)
        self.register("drive.read_file_content", self._handle_drive_read_file)

    async def execute(self, tool_name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and dispatch tool call."""
        handler = self._handlers.get(tool_name)
        if not handler:
            return {"success": False, "message": f"Tool '{tool_name}' is not registered in Connected Apps registry."}

        try:
            return await handler(args or {})
        except Exception as e:
            return {"success": False, "message": f"Error executing '{tool_name}': {str(e)}"}

    # Handlers
    async def _handle_gmail_search(self, args: Dict[str, Any]) -> Dict[str, Any]:
        q = args.get("query", "")
        max_r = int(args.get("max_results", 10))
        res = await google_service.gmail_get_messages(query=q, max_results=max_r)
        return res

    async def _handle_gmail_read(self, args: Dict[str, Any]) -> Dict[str, Any]:
        msg_id = args.get("message_id", "")
        if not msg_id:
            return {"success": False, "message": "message_id is required."}
        return await google_service.gmail_get_message_detail(msg_id)

    async def _handle_gmail_unread(self, args: Dict[str, Any]) -> Dict[str, Any]:
        max_r = int(args.get("max_results", 10))
        return await google_service.gmail_get_unread(max_results=max_r)

    async def _handle_gmail_draft(self, args: Dict[str, Any]) -> Dict[str, Any]:
        to = args.get("to", "")
        sub = args.get("subject", "Note from GOKU AI")
        body = args.get("body", "")
        return await google_service.gmail_create_draft(to, sub, body)

    async def _handle_gmail_send(self, args: Dict[str, Any]) -> Dict[str, Any]:
        to = args.get("to", "")
        sub = args.get("subject", "")
        body = args.get("body", "")
        confirmed = bool(args.get("confirmed", False))
        return await google_service.gmail_send_email(to, sub, body, confirmed=confirmed)

    async def _handle_gmail_reply(self, args: Dict[str, Any]) -> Dict[str, Any]:
        msg_id = args.get("message_id", "")
        body = args.get("body", "")
        send_now = bool(args.get("send_now", False))
        return await google_service.gmail_reply_email(msg_id, body, send_now=send_now)

    async def _handle_gmail_mark_read(self, args: Dict[str, Any]) -> Dict[str, Any]:
        msg_id = args.get("message_id", "")
        read = bool(args.get("read", True))
        return await google_service.gmail_mark_read(msg_id, read=read)

    async def _handle_gmail_archive(self, args: Dict[str, Any]) -> Dict[str, Any]:
        msg_id = args.get("message_id", "")
        return await google_service.gmail_archive(msg_id)

    async def _handle_spotify_now_playing(self, args: Dict[str, Any]) -> Dict[str, Any]:
        return await spotify_service.get_currently_playing()

    async def _handle_spotify_search_tracks(self, args: Dict[str, Any]) -> Dict[str, Any]:
        q = args.get("query", "")
        limit = int(args.get("limit", 8))
        return await spotify_service.search_tracks(q, limit=limit)

    async def _handle_spotify_search_playlists(self, args: Dict[str, Any]) -> Dict[str, Any]:
        q = args.get("query", "")
        limit = int(args.get("limit", 6))
        return await spotify_service.search_playlists(q, limit=limit)

    async def _handle_spotify_play_track(self, args: Dict[str, Any]) -> Dict[str, Any]:
        q = args.get("query") or args.get("uri") or args.get("track_name", "")
        return await spotify_service.play_track(q)

    async def _handle_spotify_play_playlist(self, args: Dict[str, Any]) -> Dict[str, Any]:
        q = args.get("query") or args.get("uri") or args.get("playlist_name", "")
        return await spotify_service.play_playlist(q)

    async def _handle_spotify_pause(self, args: Dict[str, Any]) -> Dict[str, Any]:
        return await spotify_service.pause_playback()

    async def _handle_spotify_resume(self, args: Dict[str, Any]) -> Dict[str, Any]:
        return await spotify_service.resume_playback()

    async def _handle_spotify_skip(self, args: Dict[str, Any]) -> Dict[str, Any]:
        direction = args.get("direction", "next")
        return await spotify_service.skip_track(direction)

    async def _handle_spotify_volume(self, args: Dict[str, Any]) -> Dict[str, Any]:
        val = int(args.get("level", 50))
        return await spotify_service.set_volume(val)

    async def _handle_spotify_recently_played(self, args: Dict[str, Any]) -> Dict[str, Any]:
        limit = int(args.get("limit", 10))
        return await spotify_service.get_recently_played(limit)

    async def _handle_spotify_devices(self, args: Dict[str, Any]) -> Dict[str, Any]:
        return await spotify_service.get_devices()

    async def _handle_calendar_get_events(self, args: Dict[str, Any]) -> Dict[str, Any]:
        time_min = args.get("time_min")
        max_r = int(args.get("max_results", 15))
        return await google_service.calendar_get_events(time_min=time_min, max_results=max_r)

    async def _handle_calendar_daily_schedule(self, args: Dict[str, Any]) -> Dict[str, Any]:
        return await google_service.calendar_get_daily_schedule()

    async def _handle_calendar_create_event(self, args: Dict[str, Any]) -> Dict[str, Any]:
        summary = args.get("summary", "New Meeting")
        start = args.get("start_time", "")
        end = args.get("end_time")
        desc = args.get("description", "")
        loc = args.get("location", "")
        return await google_service.calendar_create_event(summary, start, end, desc, loc)

    async def _handle_calendar_delete_event(self, args: Dict[str, Any]) -> Dict[str, Any]:
        ev_id = args.get("event_id", "")
        confirmed = bool(args.get("confirmed", False))
        return await google_service.calendar_delete_event(ev_id, confirmed=confirmed)

    async def _handle_drive_search(self, args: Dict[str, Any]) -> Dict[str, Any]:
        q = args.get("query", "")
        mime = args.get("mime_type", "")
        max_r = int(args.get("max_results", 15))
        return await google_service.drive_search_files(query=q, mime_type=mime, max_results=max_r)

    async def _handle_drive_find_docs(self, args: Dict[str, Any]) -> Dict[str, Any]:
        q = args.get("query", "")
        return await google_service.drive_find_documents(query=q)

    async def _handle_drive_read_file(self, args: Dict[str, Any]) -> Dict[str, Any]:
        fid = args.get("file_id", "")
        return await google_service.drive_read_file_content(fid)


tool_registry = ConnectedAppsToolRegistry()

