"""
CHASE Desktop Pet - Chat Panel
A floating tkinter Toplevel window for chatting with CHASE.
Connects to the FastAPI backend at port 8000.
"""
import tkinter as tk
from tkinter import scrolledtext
import threading
import json
import urllib.request
import urllib.parse
import urllib.error
import time


class ChatPanel:
    def __init__(self, parent_root, settings: dict):
        self.settings = settings
        self.backend_url = settings.get("backend_url", "http://127.0.0.1:8000")
        self.conversation_id = settings.get("conversation_id")
        self.panel = None
        self.visible = False
        self.parent = parent_root
        self.on_state_change = None  # callback: fn(state_name)
        self.messages = []  # list of {"role": "user"|"assistant", "content": str}

    def toggle(self, x: int = None, y: int = None, pet_w: int = 200, pet_h: int = 228):
        if self.visible:
            self.hide()
        else:
            self.show(x, y, pet_w, pet_h)

    def _calculate_geometry(self, x: int = None, y: int = None, pet_w: int = 200, pet_h: int = 228):
        """Calculate screen-safe geometry ensuring chat box is 100% visible and never cut off."""
        try:
            screen_w = self.parent.winfo_screenwidth()
            screen_h = self.parent.winfo_screenheight()
        except Exception:
            screen_w = 1920
            screen_h = 1080

        panel_w = 400
        # Adaptive height to avoid taskbar clipping on lower resolutions (e.g. 768p)
        panel_h = min(540, max(380, screen_h - 120))

        if x is not None and y is not None:
            # Try right side of the character first
            target_x = x + pet_w + 14
            if target_x + panel_w > screen_w - 20:
                # Character is on right side of screen; place to the left of character
                target_x = x - panel_w - 14
            if target_x < 20 or (target_x + panel_w > screen_w):
                # If neither left nor right fits, center horizontally
                target_x = max(20, (screen_w - panel_w) // 2)

            # Align vertically near character top
            target_y = y
            # Ensure panel bottom is never below taskbar (at least 60px padding)
            if target_y + panel_h > screen_h - 60:
                target_y = max(35, (screen_h - 60) - panel_h)
            # Ensure panel top is not off top screen
            if target_y < 35:
                target_y = 35
        else:
            # Center on screen if no coordinates provided
            target_x = max(20, (screen_w - panel_w) // 2)
            target_y = max(35, (screen_h - panel_h) // 2)

        return panel_w, panel_h, target_x, target_y

    def show(self, x: int = None, y: int = None, pet_w: int = 200, pet_h: int = 228):
        panel_w, panel_h, target_x, target_y = self._calculate_geometry(x, y, pet_w, pet_h)

        if self.panel is not None and self.panel.winfo_exists():
            self.panel.geometry(f"{panel_w}x{panel_h}+{target_x}+{target_y}")
            self.panel.deiconify()
            self.panel.lift()
            self.panel.focus_force()
            if hasattr(self, 'input_entry') and self.input_entry:
                self.input_entry.focus_set()
            self.visible = True
            return

        # Create panel window
        self.panel = tk.Toplevel(self.parent)
        self.panel.title("Chat with CHASE")
        self.panel.geometry(f"{panel_w}x{panel_h}+{target_x}+{target_y}")
        self.panel.configure(bg="#0d1117")
        self.panel.resizable(True, True)
        self.panel.attributes("-topmost", True)
        self.panel.minsize(320, 360)
        self.panel.protocol("WM_DELETE_WINDOW", self.hide)

        # Header
        header = tk.Frame(self.panel, bg="#161b22", height=44)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        tk.Label(header, text="  CHASE AI Assistant", bg="#161b22", fg="#58a6ff",
                 font=("Segoe UI Semibold", 12)).pack(side=tk.LEFT, pady=10)
        tk.Button(header, text="X", bg="#161b22", fg="#8b949e",
                  relief=tk.FLAT, command=self.hide,
                  cursor="hand2", font=("Segoe UI", 10)).pack(side=tk.RIGHT, padx=8)

        # Chat history
        self.chat_display = scrolledtext.ScrolledText(
            self.panel, bg="#0d1117", fg="#c9d1d9",
            font=("Consolas", 10), relief=tk.FLAT,
            wrap=tk.WORD, state=tk.DISABLED,
            insertbackground="#58a6ff",
            selectbackground="#264f78",
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True, padx=8, pady=(4, 0))

        # Configure text tags
        self.chat_display.tag_config("user", foreground="#79c0ff",
                                     font=("Segoe UI", 10, "bold"))
        self.chat_display.tag_config("chase", foreground="#56d364",
                                     font=("Segoe UI", 10, "bold"))
        self.chat_display.tag_config("text", foreground="#c9d1d9",
                                     font=("Segoe UI", 10))
        self.chat_display.tag_config("thinking", foreground="#8b949e",
                                     font=("Segoe UI", 9, "italic"))
        self.chat_display.tag_config("error", foreground="#f85149",
                                     font=("Segoe UI", 9, "italic"))

        # Restore messages
        for msg in self.messages:
            self._display_message(msg["role"], msg["content"], save=False)

        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status = tk.Label(self.panel, textvariable=self.status_var,
                          bg="#0d1117", fg="#6e7681",
                          font=("Segoe UI", 9), anchor=tk.W)
        status.pack(fill=tk.X, padx=10, pady=(0, 2))

        # Input area
        input_frame = tk.Frame(self.panel, bg="#161b22", pady=6)
        input_frame.pack(fill=tk.X, padx=0, pady=0)

        self.input_var = tk.StringVar()
        self.input_entry = tk.Entry(
            input_frame, textvariable=self.input_var,
            bg="#21262d", fg="#c9d1d9",
            insertbackground="#58a6ff",
            relief=tk.FLAT, font=("Segoe UI", 11),
            bd=0,
        )
        self.input_entry.pack(side=tk.LEFT, fill=tk.X, expand=True,
                              padx=(10, 6), ipady=8)
        self.input_entry.bind("<Return>", lambda e: self._send())
        self.input_entry.bind("<KP_Enter>", lambda e: self._send())
        self.input_entry.focus_set()

        self.send_btn = tk.Button(
            input_frame, text="Send", bg="#238636", fg="white",
            relief=tk.FLAT, font=("Segoe UI", 10, "bold"),
            padx=14, pady=6, cursor="hand2",
            command=self._send, activebackground="#2ea043",
        )
        self.send_btn.pack(side=tk.RIGHT, padx=(0, 10))

        self.mic_btn = tk.Button(
            input_frame, text="🎤 Voice", bg="#1f6feb", fg="white",
            relief=tk.FLAT, font=("Segoe UI", 10, "bold"),
            padx=10, pady=6, cursor="hand2",
            command=self._voice_command, activebackground="#388bfd",
        )
        self.mic_btn.pack(side=tk.RIGHT, padx=(0, 6))

        self.visible = True
        self._add_greeting()

    def hide(self):
        if self.panel and self.panel.winfo_exists():
            self.panel.withdraw()
        self.visible = False

    def destroy(self):
        if self.panel and self.panel.winfo_exists():
            self.panel.destroy()
        self.panel = None
        self.visible = False

    def _voice_command(self):
        """Trigger voice command mode."""
        import webbrowser
        webbrowser.open("http://localhost:5173?voice=1")
        if self.on_state_change:
            self.on_state_change("listening")
        self._set_status("Listening for voice command via Edge...")

    def _add_greeting(self):
        if not self.messages:
            self._display_message("chase",
                "Hey! I'm CHASE. Ask me anything, or tell me to open apps, "
                "search the web, manage files, or just have a chat!", save=True)

    def _display_message(self, role: str, content: str, save: bool = True):
        if save:
            self.messages.append({"role": role, "content": content})

        if not (self.panel and self.panel.winfo_exists()):
            return

        self.chat_display.config(state=tk.NORMAL)
        if role == "user":
            self.chat_display.insert(tk.END, "\nYou: ", "user")
        elif role == "chase":
            self.chat_display.insert(tk.END, "\nCHASE: ", "chase")
        elif role == "thinking":
            self.chat_display.insert(tk.END, "\n", "")
            self.chat_display.insert(tk.END, content, "thinking")
            self.chat_display.insert(tk.END, "\n", "")
            self.chat_display.config(state=tk.DISABLED)
            self.chat_display.see(tk.END)
            return
        elif role == "error":
            self.chat_display.insert(tk.END, "\n", "")
            self.chat_display.insert(tk.END, content, "error")
            self.chat_display.insert(tk.END, "\n", "")
            self.chat_display.config(state=tk.DISABLED)
            self.chat_display.see(tk.END)
            return

        self.chat_display.insert(tk.END, content + "\n", "text")
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)

    def _set_status(self, text: str):
        if self.panel and self.panel.winfo_exists():
            self.status_var.set(text)

    def _send(self):
        text = self.input_var.get().strip()
        if not text:
            return
        self.input_var.set("")
        self._display_message("user", text)
        self.send_btn.config(state=tk.DISABLED, text="...")
        self._set_status("CHASE is thinking...")

        if self.on_state_change:
            self.on_state_change("thinking")

        def do_request():
            try:
                # Build request body
                payload = {
                    "message": text,
                    "conversation_id": self.conversation_id,
                }
                data = json.dumps(payload).encode("utf-8")
                req = urllib.request.Request(
                    f"{self.backend_url}/api/ai/chat",
                    data=data,
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=60) as resp:
                    result = json.loads(resp.read())
                    reply = result.get("content") or result.get("message") or "..."
                    conv_id = result.get("conversation_id")
                    if conv_id:
                        self.conversation_id = conv_id
                        self.settings["conversation_id"] = conv_id

                self.parent.after(0, lambda: self._on_reply(reply))
            except urllib.error.URLError as e:
                # Backend not running — use local fallback
                fallback = self._local_fallback(text)
                self.parent.after(0, lambda: self._on_reply(fallback))
            except Exception as e:
                err = f"[Error: {str(e)[:80]}]"
                self.parent.after(0, lambda: self._on_error(err))

        threading.Thread(target=do_request, daemon=True).start()

    def _on_reply(self, reply: str):
        self._display_message("chase", reply)
        self._set_status("Ready")
        if self.send_btn and self.panel and self.panel.winfo_exists():
            self.send_btn.config(state=tk.NORMAL, text="Send")
        if self.on_state_change:
            self.on_state_change("speaking")
            # Return to idle after ~2s per 50 chars
            duration = max(2000, len(reply) * 40)
            self.parent.after(min(duration, 8000), lambda: self.on_state_change("idle"))

    def _on_error(self, msg: str):
        self._display_message("error", msg)
        self._set_status("Error — is the backend running?")
        if self.send_btn and self.panel and self.panel.winfo_exists():
            self.send_btn.config(state=tk.NORMAL, text="Send")
        if self.on_state_change:
            self.on_state_change("idle")

    def _local_fallback(self, text: str) -> str:
        """Simple offline fallback when backend is unavailable."""
        text_lower = text.lower()
        if any(w in text_lower for w in ["hello", "hi", "hey"]):
            return "Hey there! I'm CHASE. My backend isn't running right now, but I'm still here!"
        elif "time" in text_lower:
            import datetime
            return f"It's {datetime.datetime.now().strftime('%I:%M %p')} right now!"
        elif "date" in text_lower:
            import datetime
            return f"Today is {datetime.datetime.now().strftime('%A, %B %d, %Y')}."
        elif any(w in text_lower for w in ["how are", "how do you"]):
            return "I'm doing great, floating here on your desktop! Start the backend to unlock my full powers."
        elif "help" in text_lower:
            return ("I can help with: chatting, opening apps, searching the web, "
                    "reading documents, generating invoices, and more. Start the backend first!")
        elif any(w in text_lower for w in ["bye", "goodbye", "exit", "quit"]):
            return "Bye! I'll be right here whenever you need me!"
        else:
            return ("I need my backend running to answer that properly. "
                    "Run 'scripts\\start.ps1' to start the backend!")

