"""
CHASE Desktop Pet - Main Transparent Window
Uses tkinter + ctypes for a true transparent, frameless, always-on-top window.
Embeds the Three.js character via a local HTTP server + WebView2 (Edge).
Falls back to a pure-tkinter canvas character if no WebView2 available.
"""
import tkinter as tk
from tkinter import ttk
import threading
import ctypes
import ctypes.wintypes
import subprocess
import sys
import os
import pathlib
import http.server
import socketserver
import json
import time
import random
import math

# Ensure desktop_pet directory is in sys.path
_PET_DIR = pathlib.Path(__file__).parent.resolve()
if str(_PET_DIR) not in sys.path:
    sys.path.insert(0, str(_PET_DIR))

try:
    from settings_persistence import update_position, update as update_setting
except ImportError:
    from .settings_persistence import update_position, update as update_setting

# Windows constants
WS_EX_LAYERED    = 0x00080000
WS_EX_TRANSPARENT = 0x00000020
WS_EX_TOPMOST    = 0x00000008
WS_EX_TOOLWINDOW = 0x00000080
GWL_EXSTYLE      = -20
LWA_COLORKEY     = 0x00000001
LWA_ALPHA        = 0x00000002
SW_HIDE          = 0
SW_SHOW          = 5

# Color key for transparency (pure magenta — unlikely to appear in character)
TRANSPARENT_COLOR = "#FF00FF"
TRANSPARENT_COLOR_REF = 0x00FF00FF  # COLORREF BGR format


def _apply_window_flags(hwnd):
    """Apply layered + click-through flags to a Win32 window handle."""
    user32 = ctypes.windll.user32
    style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
    style |= WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_TOOLWINDOW
    user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)
    # Set color key transparency
    user32.SetLayeredWindowAttributes(hwnd, TRANSPARENT_COLOR_REF, 0, LWA_COLORKEY)


def _remove_click_through(hwnd):
    """Disable click-through so mouse events are captured."""
    user32 = ctypes.windll.user32
    style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
    style &= ~WS_EX_TRANSPARENT
    style |= WS_EX_LAYERED | WS_EX_TOOLWINDOW
    user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)
    user32.SetLayeredWindowAttributes(hwnd, TRANSPARENT_COLOR_REF, 0, LWA_COLORKEY)


def _enable_click_through(hwnd):
    """Re-enable click-through."""
    user32 = ctypes.windll.user32
    style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
    style |= WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_TOOLWINDOW
    user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)
    user32.SetLayeredWindowAttributes(hwnd, TRANSPARENT_COLOR_REF, 0, LWA_COLORKEY)


class HTMLServer:
    """Minimal HTTP server to serve the character HTML file."""
    def __init__(self, directory: str, port: int = 8765):
        self.directory = directory
        self.port = port
        self.server = None
        self.thread = None

    def start(self):
        directory = self.directory

        class Handler(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, directory=directory, **kwargs)

            def log_message(self, format, *args):
                pass  # suppress logs

        self.server = socketserver.TCPServer(("127.0.0.1", self.port), Handler)
        self.server.allow_reuse_address = True
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True,
                                        name="HTMLServer")
        self.thread.start()
        print(f"[HTMLServer] Serving {self.directory} on port {self.port}")

    def stop(self):
        if self.server:
            self.server.shutdown()

    def get_url(self):
        return f"http://127.0.0.1:{self.port}/character_renderer.html"


class CanvasPetCharacter:
    """
    Renders the Goku-inspired 3D anime desktop companion in pure tkinter canvas.
    Supports modular spiky hairstyles, martial arts gi, anime eyes, dynamic aura,
    and powerup animations.
    """
    def __init__(self, canvas: tk.Canvas, size: int = 280):
        self.canvas = canvas
        self.size = size
        self.scale = size / 280
        self.state = "idle"
        self.walk_phase = 0.0
        self.idle_phase = 0.0
        self.blink_timer = 0
        self.blink_open = True
        self.mouth_open = 0.0
        self.anim_running = False

        # Character appearance defaults (GOKU Minecraft Voxel Companion)
        self.character_type = "voxel"
        self.skin = "#ffcd94"
        self.eye_color = "#00CFFF"
        self.hair = "#3d2314"
        self.hair_style = "classic_spiky"
        self.transformation = "base"
        self.shirt = "#18181b"      # Signature Black Hoodie
        self.secondary_color = "#00CFFF" # Cyan hoodie accents & "G" emblem
        self.pants = "#18181b"      # Black Trousers
        self.undershirt = "#00CFFF"
        self.sash = "#00CFFF"
        self.wristband = "#00CFFF"
        self.shoes = "#00CFFF"      # Cyan & White sneakers
        self.headphones = True
        self.headphones_color = "#00CFFF"
        self.aura_color = ""
        self.facing = 0  # 1 = right, -1 = left, 0 = forward

        self._items = []
        self.anim_job = None

    def s(self, v):
        """Scale a pixel value."""
        return int(v * self.scale)

    def rect(self, x, y, w, h, color, **kw):
        item = self.canvas.create_rectangle(
            self.s(x), self.s(y), self.s(x+w), self.s(y+h),
            fill=color, outline="", tags="pet", **kw
        )
        self._items.append(item)
        return item

    def oval(self, x1, y1, x2, y2, color, **kw):
        item = self.canvas.create_oval(
            self.s(x1), self.s(y1), self.s(x2), self.s(y2),
            fill=color, outline="", tags="pet", **kw
        )
        self._items.append(item)
        return item

    def poly(self, *coords, color, **kw):
        scaled = [self.s(c) for c in coords]
        item = self.canvas.create_polygon(*scaled, fill=color, outline="", tags="pet", **kw)
        self._items.append(item)
        return item

    def clear(self):
        self.canvas.delete("all")
        self._items = []

    def apply_character_config(self, cfg: dict):
        """Update character colors and style from configuration."""
        if not cfg:
            return
        if "characterType" in cfg:
            self.character_type = cfg.get("characterType", self.character_type)
        # Support both nested frontend structure and flat pet_settings structure
        if "hair" in cfg and isinstance(cfg["hair"], dict):
            self.hair = cfg["hair"].get("color", self.hair)
            self.hair_style = cfg["hair"].get("style", self.hair_style)
            self.skin = cfg.get("body", {}).get("skinTone", self.skin)
            self.eye_color = cfg.get("face", {}).get("eyeColor", self.eye_color)
            c = cfg.get("clothing", {})
            self.shirt = c.get("primaryColor", self.shirt)
            self.secondary_color = c.get("secondaryColor", self.secondary_color)
            self.pants = c.get("primaryColor", self.pants)
            self.undershirt = c.get("secondaryColor", self.undershirt)
            self.sash = c.get("sashColor", self.sash)
            self.wristband = c.get("wristbandColor", self.wristband)
            self.shoes = c.get("bootColor", self.shoes)
            acc = cfg.get("accessories", {})
            if isinstance(acc, dict):
                self.headphones = acc.get("headphones", self.headphones)
                self.headphones_color = acc.get("headphonesColor", self.headphones_color)
            self.transformation = cfg.get("transformation", "base")
            self.aura_color = cfg.get("effects", {}).get("auraColor", "")
        else:
            self.skin = cfg.get("skinTone", self.skin)
            self.eye_color = cfg.get("eyeColor", self.eye_color)
            self.hair = cfg.get("hairColor", self.hair)
            self.hair_style = cfg.get("hairStyle", self.hair_style)
            self.transformation = cfg.get("transformation", self.transformation)
            self.shirt = cfg.get("shirtColor", self.shirt)
            self.secondary_color = cfg.get("secondaryColor", self.secondary_color)
            self.pants = cfg.get("pantsColor", self.pants)
            self.undershirt = cfg.get("undershirtColor", self.undershirt)
            self.sash = cfg.get("sashColor", self.sash)
            self.wristband = cfg.get("wristbandColor", self.wristband)
            self.shoes = cfg.get("shoesColor", self.shoes)
            self.aura_color = cfg.get("auraColor", self.aura_color)
            if "headphones" in cfg:
                self.headphones = cfg["headphones"]
            if "headphonesColor" in cfg:
                self.headphones_color = cfg["headphonesColor"]

    def draw(self, body_offset_y=0, leg_l=0, leg_r=0, arm_l=0, arm_r=0, stride_x=0, lift_l=0, lift_r=0):
        """Draw character at current animation offsets."""
        self.clear()
        cx = 140  # center x in 280px wide canvas
        body_y = int(body_offset_y)
        head_y = 20 + body_y

        if self.character_type == "voxel":
            self._draw_voxel(cx, body_y, head_y, leg_l, leg_r, arm_l, arm_r, stride_x, lift_l, lift_r)
        else:
            self._draw_anime(cx, body_y, head_y, leg_l, leg_r, arm_l, arm_r)

    def _draw_voxel(self, cx, body_y, head_y, leg_l, leg_r, arm_l, arm_r, stride_x=0, lift_l=0, lift_r=0):
        """Draw authentic Minecraft voxel GOKU on the canvas with directional stride."""
        fx = getattr(self, "facing", 0)

        # 1. Ground Shadow
        self.oval(cx - 50, 255, cx + 50, 268, "#222222")

        # Leg & stride offsets
        leg_l_x = -stride_x * fx if fx != 0 else 0
        leg_r_x = stride_x * fx if fx != 0 else 0
        leg_l_y = leg_l - lift_l
        leg_r_y = leg_r - lift_r

        # 2. Cyan & White Blocky Sneakers
        # Left shoe
        self.rect(cx - 36 + leg_l_x, 226 + body_y + leg_l_y, 30, 16, self.shoes)
        self.rect(cx - 38 + leg_l_x, 240 + body_y + leg_l_y, 33, 6, "#ffffff")
        self.rect(cx - 30 + leg_l_x, 230 + body_y + leg_l_y, 18, 4, "#ffffff")
        # Right shoe
        self.rect(cx + 6 + leg_r_x, 226 + body_y + leg_r_y, 30, 16, self.shoes)
        self.rect(cx + 5 + leg_r_x, 240 + body_y + leg_r_y, 33, 6, "#ffffff")
        self.rect(cx + 12 + leg_r_x, 230 + body_y + leg_r_y, 18, 4, "#ffffff")

        # 3. Black Rectangular Trousers
        self.rect(cx - 34 + leg_l_x, 168 + body_y + leg_l_y, 26, 60, self.pants)
        self.rect(cx + 8 + leg_r_x, 168 + body_y + leg_r_y, 26, 60, self.pants)

        # 4. Signature Black Hoodie Torso
        torso_lean = fx * (6 if self.state == "running" else (2 if self.state == "walking" else 0))
        self.rect(cx - 38 + torso_lean, 92 + body_y, 76, 78, self.shirt)
        # Bottom cyan waist trim
        self.rect(cx - 38 + torso_lean, 160 + body_y, 76, 10, self.secondary_color)
        # Cyan drawstrings
        self.rect(cx - 14 + torso_lean, 96 + body_y, 4, 30, self.secondary_color)
        self.rect(cx + 10 + torso_lean, 96 + body_y, 4, 30, self.secondary_color)

        # Stylized Voxel "G" Logo on chest
        self.rect(cx - 10 + torso_lean, 116 + body_y, 20, 4, self.secondary_color)   # top bar
        self.rect(cx - 10 + torso_lean, 116 + body_y, 5, 24, self.secondary_color)   # left spine
        self.rect(cx - 10 + torso_lean, 136 + body_y, 20, 4, self.secondary_color)   # bottom bar
        self.rect(cx + 5 + torso_lean, 126 + body_y, 5, 14, self.secondary_color)    # right lower
        self.rect(cx + torso_lean, 126 + body_y, 10, 4, "#ffffff")                   # center bar

        # 5. Blocky Arms & Hands (swing opposite to legs)
        arm_l_x = stride_x * fx if fx != 0 else 0
        arm_r_x = -stride_x * fx if fx != 0 else 0
        # Left Arm
        self.rect(cx - 64 + arm_l_x, 94 + body_y + arm_l, 24, 52, self.shirt)
        self.rect(cx - 64 + arm_l_x, 144 + body_y + arm_l, 24, 8, self.secondary_color)
        self.rect(cx - 62 + arm_l_x, 152 + body_y + arm_l, 20, 18, self.skin)
        # Right Arm
        self.rect(cx + 40 + arm_r_x, 94 + body_y + arm_r, 24, 52, self.shirt)
        self.rect(cx + 40 + arm_r_x, 144 + body_y + arm_r, 24, 8, self.secondary_color)
        self.rect(cx + 42 + arm_r_x, 152 + body_y + arm_r, 20, 18, self.skin)

        # 6. Neck & Cube Head
        head_shift = fx * 4 + torso_lean
        self.rect(cx - 16 + head_shift, 82 + body_y, 32, 12, self.skin)
        self.rect(cx - 36 + head_shift, head_y + 10, 72, 70, self.skin)
        # Brown Hair cap
        self.rect(cx - 38 + head_shift, head_y + 8, 76, 26, self.hair)
        self.rect(cx - 36 + head_shift, head_y + 30, 72, 12, self.hair)
        self.rect(cx - 38 + head_shift, head_y + 30, 8, 24, self.hair)
        self.rect(cx + 30 + head_shift, head_y + 30, 8, 24, self.hair)

        # 7. Headset
        if self.headphones:
            # Arch over head
            self.rect(cx - 42 + head_shift, head_y + 6, 84, 8, "#18181b")
            # Left Earcup
            self.rect(cx - 46 + head_shift, head_y + 32, 10, 32, self.headphones_color)
            # Right Earcup
            self.rect(cx + 36 + head_shift, head_y + 32, 10, 32, self.headphones_color)
            # Microphone boom pointing towards motion
            mic_x = (cx + 22 + head_shift) if fx >= 0 else (cx - 38 + head_shift)
            mic_tip = (cx + 14 + head_shift) if fx >= 0 else (cx - 22 + head_shift)
            self.rect(mic_x, head_y + 58, 16, 4, "#18181b")
            self.rect(mic_tip, head_y + 56, 8, 8, self.headphones_color)

        # 8. Eyes & Eyebrows (shift towards facing direction)
        eye_shift = fx * 6 + head_shift
        if self.blink_open and self.state != "sleeping":
            # Left Eye
            self.rect(cx - 26 + eye_shift, head_y + 38, 16, 16, "#ffffff")
            self.rect(cx - 22 + eye_shift, head_y + 40, 10, 10, self.eye_color)
            self.rect(cx - 18 + eye_shift, head_y + 40, 4, 4, "#ffffff")
            # Right Eye
            self.rect(cx + 10 + eye_shift, head_y + 38, 16, 16, "#ffffff")
            self.rect(cx + 12 + eye_shift, head_y + 40, 10, 10, self.eye_color)
            self.rect(cx + 16 + eye_shift, head_y + 40, 4, 4, "#ffffff")
        else:
            # Eyelids closed
            self.rect(cx - 26 + eye_shift, head_y + 44, 16, 4, "#333333")
            self.rect(cx + 10 + eye_shift, head_y + 44, 16, 4, "#333333")

        # Eyebrows
        self.rect(cx - 26 + eye_shift, head_y + 34, 16, 3, self.hair)
        self.rect(cx + 10 + eye_shift, head_y + 34, 16, 3, self.hair)

        # Mouth
        mouth_h = max(4, int(4 + self.mouth_open * 10))
        self.rect(cx - 10 + head_shift, head_y + 64, 20, mouth_h, "#78350f")

        # 9. Props for specific states
        if self.state in ("sitting", "interacting"):
            # Blocky laptop
            self.rect(cx - 32, 178 + body_y, 64, 14, "#27272a")
            self.rect(cx - 30, 146 + body_y, 60, 34, "#18181b")
            self.rect(cx - 28, 148 + body_y, 56, 30, "#00CFFF")
            self.rect(cx - 6, 160 + body_y, 12, 6, "#ffffff")
        elif self.state == "thinking":
            # Floating pixel question mark
            self.rect(cx + 18, head_y - 28, 16, 5, "#FFD700")
            self.rect(cx + 29, head_y - 23, 5, 8, "#FFD700")
            self.rect(cx + 23, head_y - 15, 6, 5, "#FFD700")
            self.rect(cx + 23, head_y - 6, 5, 5, "#FFD700")
        elif self.state == "success":
            # Floating green checkmark
            self.poly(cx - 12, head_y - 14, cx - 4, head_y - 4, cx + 16, head_y - 24, color="#55FF55")
        elif self.state == "sleeping":
            # Floating cyan Z's
            self.rect(cx + 20, head_y - 18, 12, 3, "#00CFFF")
            self.rect(cx + 24, head_y - 12, 8, 3, "#00CFFF")

        # State Indicator dot
        state_colors = {
            "idle": "#00ff88", "walking": "#ffd700", "greeting": "#ff69b4",
            "thinking": "#9b59b6", "speaking": "#e74c3c", "sleeping": "#3498db",
            "listening": "#1abc9c", "happy": "#f39c12", "celebrating": "#ff6b6b",
            "powerup": "#facc15", "running": "#f97316", "victory": "#a855f7"
        }
        dot_color = state_colors.get(self.state, "#aaaaaa")
        self.oval(cx + 42, 80 + body_y, cx + 56, 94 + body_y, dot_color)

    def _draw_anime(self, cx, body_y, head_y, leg_l, leg_r, arm_l, arm_r):
        """Draw anime character at current animation offsets."""

        # --- 1. DYNAMIC AURA & KI EFFECTS ---
        aura_col = None
        if self.aura_color:
            aura_col = self.aura_color
        elif self.transformation == "golden":
            aura_col = "#eab308"
        elif self.transformation == "blue":
            aura_col = "#06b6d4"
        elif self.transformation == "crimson":
            aura_col = "#ef4444"
        elif self.transformation == "silver":
            aura_col = "#cbd5e1"
        elif self.transformation == "custom":
            aura_col = "#a855f7"

        if aura_col:
            # Pulsing flame aura silhouette
            jitter = random.randint(-2, 2)
            self.oval(cx-90+jitter, head_y-45, cx+90-jitter, 258+body_y, aura_col)
            # Radiant inner core
            inner_col = "#ffffff" if self.transformation == "silver" else "#fef08a"
            self.oval(cx-70, head_y-25, cx+70, 240+body_y, inner_col)
            # Lightning arcs
            if self.transformation in ("golden", "blue", "silver"):
                self.poly(cx-75, 80+body_y, cx-60, 110+body_y, cx-80, 140+body_y, cx-72, 110+body_y, color="#ffffff")
                self.poly(cx+75, 75+body_y, cx+60, 105+body_y, cx+80, 135+body_y, cx+72, 105+body_y, color="#ffffff")

        # Ground Shadow
        self.oval(cx-52, 255, cx+52, 268, "#222222")

        # --- 2. MARTIAL ARTS COMBAT BOOTS ---
        # Left boot
        self.rect(cx-54, 218+body_y+leg_l, 44, 20, self.shoes)
        self.rect(cx-55, 238+body_y+leg_l, 46, 6, "#334155")
        # Right boot
        self.rect(cx+10, 218+body_y+leg_r, 44, 20, self.shoes)
        self.rect(cx+9, 238+body_y+leg_r, 46, 6, "#334155")

        # --- 3. BAGGY GI TROUSERS ---
        self.rect(cx-50, 168+body_y+leg_l, 38, 52, self.pants)
        self.rect(cx+12, 168+body_y+leg_r, 38, 52, self.pants)

        # --- 4. MARTIAL ARTS GI VEST ---
        self.rect(cx-52, 98+body_y, 104, 62, self.shirt)
        # Deep V-Neck Cutout displaying Navy Undershirt
        self.poly(cx-24, 98+body_y, cx, 128+body_y, cx+24, 98+body_y, color=self.undershirt)

        # Belt Sash
        self.rect(cx-54, 158+body_y, 108, 14, self.sash)
        # Flowing sash ribbons blowing dynamically
        self.poly(cx+12, 166+body_y, cx+18, 204+body_y, cx+26, 170+body_y, color=self.sash)
        self.poly(cx+6, 168+body_y, cx-4, 196+body_y, cx+12, 172+body_y, color=self.sash)

        # --- 5. MUSCULAR ARMS & WRISTBANDS ---
        # Left arm
        self.rect(cx-72, 98+body_y+arm_l, 22, 50, self.skin)
        self.rect(cx-74, 148+body_y+arm_l, 26, 16, self.wristband)
        self.oval(cx-72, 164+body_y+arm_l, cx-50, 186+body_y+arm_l, self.skin)
        # Right arm
        self.rect(cx+50, 98+body_y+arm_r, 22, 50, self.skin)
        self.rect(cx+48, 148+body_y+arm_r, 26, 16, self.wristband)
        self.oval(cx+50, 164+body_y+arm_r, cx+72, 186+body_y+arm_r, self.skin)

        # --- 6. NECK & HEAD ---
        self.rect(cx-18, 86+body_y, 36, 14, self.skin)
        self.oval(cx-48, head_y, cx+48, head_y+72, self.skin)
        # Tapered anime jaw
        self.poly(cx-30, head_y+50, cx, head_y+82, cx+30, head_y+50, color=self.skin)

        # Ears
        self.oval(cx-58, head_y+26, cx-46, head_y+54, self.skin)
        self.oval(cx+46, head_y+26, cx+58, head_y+54, self.skin)

        # --- 7. EXPRESSIVE ANIME EYES & EYEBROWS ---
        if self.blink_open:
            # Sclera
            self.oval(cx-38, head_y+24, cx-12, head_y+48, "#ffffff")
            self.oval(cx+12, head_y+24, cx+38, head_y+48, "#ffffff")
            # Irises
            self.oval(cx-34, head_y+26, cx-16, head_y+46, self.eye_color)
            self.oval(cx+16, head_y+26, cx+34, head_y+46, self.eye_color)
            # Pupils
            self.oval(cx-29, head_y+30, cx-21, head_y+42, "#000000")
            self.oval(cx+21, head_y+30, cx+29, head_y+42, "#000000")
            # Signature double anime glints
            self.oval(cx-26, head_y+28, cx-22, head_y+34, "#ffffff")
            self.oval(cx+24, head_y+28, cx+28, head_y+34, "#ffffff")
            self.oval(cx-31, head_y+38, cx-28, head_y+42, "#ffffff")
            self.oval(cx+19, head_y+38, cx+22, head_y+42, "#ffffff")
        else:
            # Closed eyelids (blink)
            self.rect(cx-38, head_y+35, 26, 4, "#333333")
            self.rect(cx+12, head_y+35, 26, 4, "#333333")

        # Sharp anime combat eyebrows
        self.poly(cx-42, head_y+18, cx-10, head_y+24, cx-12, head_y+20, cx-40, head_y+15, color=self.hair)
        self.poly(cx+10, head_y+24, cx+42, head_y+18, cx+40, head_y+15, cx+12, head_y+20, color=self.hair)

        # Small anime nose & mouth
        self.poly(cx-3, head_y+48, cx, head_y+43, cx+3, head_y+48, color="#b07a52")
        mouth_h = max(4, int(4 + self.mouth_open * 10))
        self.rect(cx-14, head_y+62, 28, mouth_h, "#78350f")

        # --- 8. MODULAR SPIKY ANIME HAIR ---
        if self.hair_style == "upright_spikes" or self.transformation in ("golden", "blue"):
            # Soaring vertical spikes (Ascended / Super Saiyan)
            self.poly(cx-20, head_y+15, cx, head_y-58, cx+20, head_y+15, color=self.hair)
            self.poly(cx-35, head_y+20, cx-26, head_y-48, cx-6, head_y+10, color=self.hair)
            self.poly(cx+6, head_y+10, cx+26, head_y-48, cx+35, head_y+20, color=self.hair)
            self.poly(cx-48, head_y+32, cx-56, head_y-32, cx-20, head_y+15, color=self.hair)
            self.poly(cx+20, head_y+15, cx+56, head_y-32, cx+48, head_y+32, color=self.hair)
            # Front bangs
            self.poly(cx-20, head_y+12, cx-10, head_y+30, cx, head_y+12, color=self.hair)
            self.poly(cx, head_y+12, cx+10, head_y+30, cx+20, head_y+12, color=self.hair)
        elif self.hair_style == "wild_messy" or self.transformation in ("crimson", "silver"):
            # Explosive wild spikes
            self.poly(cx-22, head_y+15, cx, head_y-52, cx+22, head_y+15, color=self.hair)
            self.poly(cx-40, head_y+25, cx-48, head_y-42, cx-12, head_y+10, color=self.hair)
            self.poly(cx+12, head_y+10, cx+48, head_y-42, cx+40, head_y+25, color=self.hair)
            self.poly(cx-52, head_y+38, cx-72, head_y-20, cx-28, head_y+18, color=self.hair)
            self.poly(cx+28, head_y+18, cx+72, head_y-20, cx+52, head_y+38, color=self.hair)
            self.poly(cx-24, head_y+12, cx-14, head_y+36, cx-2, head_y+12, color=self.hair)
            self.poly(cx+2, head_y+12, cx+14, head_y+36, cx+24, head_y+12, color=self.hair)
        else:
            # Classic Goku Spiky Silhouette
            self.poly(cx-20, head_y+15, cx, head_y-40, cx+20, head_y+15, color=self.hair)
            self.poly(cx-38, head_y+22, cx-38, head_y-34, cx-8, head_y+10, color=self.hair)
            self.poly(cx+8, head_y+10, cx+38, head_y-34, cx+38, head_y+22, color=self.hair)
            self.poly(cx-52, head_y+38, cx-72, head_y-8, cx-30, head_y+20, color=self.hair)
            self.poly(cx+30, head_y+20, cx+72, head_y-8, cx+52, head_y+38, color=self.hair)
            # Forehead bangs
            self.poly(cx-24, head_y+12, cx-12, head_y+34, cx-2, head_y+12, color=self.hair)
            self.poly(cx+2, head_y+12, cx+14, head_y+34, cx+24, head_y+12, color=self.hair)
            self.poly(cx-8, head_y+10, cx, head_y+26, cx+8, head_y+10, color=self.hair)

        # State Indicator
        state_colors = {
            "idle": "#00ff88", "walking": "#ffd700", "greeting": "#ff69b4",
            "thinking": "#9b59b6", "speaking": "#e74c3c", "sleeping": "#3498db",
            "listening": "#1abc9c", "happy": "#f39c12", "celebrating": "#ff6b6b",
            "powerup": "#facc15", "running": "#f97316", "victory": "#a855f7"
        }
        dot_color = state_colors.get(self.state, "#aaaaaa")
        self.oval(cx+42, 80+body_y, cx+56, 94+body_y, dot_color)

    def set_colors(self, skin=None, eye=None, hair=None, shirt=None, pants=None, shoes=None):
        if skin: self.skin = skin
        if eye: self.eye_color = eye
        if hair: self.hair = hair
        if shirt: self.shirt = shirt
        if pants: self.pants = pants
        if shoes: self.shoes = shoes

    def set_state(self, state: str):
        self.state = state

    def start_animation(self, root):
        self.anim_running = True
        self._animate(root)

    def stop_animation(self):
        self.anim_running = False
        if self.anim_job:
            self.canvas.after_cancel(self.anim_job)

    def _animate(self, root):
        if not self.anim_running:
            return
        t = time.time()
        body_y = 0
        leg_l = leg_r = arm_l = arm_r = 0
        stride_x = lift_l = lift_r = 0

        # Blink every ~3-5 seconds
        self.blink_timer -= 0.033
        if self.blink_timer <= 0:
            self.blink_timer = random.uniform(2.5, 5.0)
            self.blink_open = False
            root.after(120, lambda: setattr(self, 'blink_open', True))

        if self.state == "idle":
            body_y = int(2 * (abs(t % 2 - 1) - 0.5))
        elif self.state == "walking":
            phase = (t * 6.5) % (2 * math.pi)
            swing = math.sin(phase)
            stride_x = int(swing * 13)
            lift_l = int(max(0, -math.cos(phase)) * 6)
            lift_r = int(max(0, math.cos(phase)) * 6)
            arm_l = -int(swing * 14)
            arm_r = int(swing * 14)
            leg_l = int(swing * 8)
            leg_r = -int(swing * 8)
            body_y = int(abs(math.sin(phase * 2)) * 4)
        elif self.state == "running":
            phase = (t * 11.0) % (2 * math.pi)
            swing = math.sin(phase)
            stride_x = int(swing * 22)
            lift_l = int(max(0, -math.cos(phase)) * 10)
            lift_r = int(max(0, math.cos(phase)) * 10)
            arm_l = -int(swing * 22)
            arm_r = int(swing * 22)
            leg_l = int(swing * 14)
            leg_r = -int(swing * 14)
            body_y = int(abs(math.sin(phase * 2)) * 7)
        elif self.state == "powerup":
            # Saiyan Energy Power-Up Tremor
            body_y = random.randint(-3, 3)
            arm_l = -18 + random.randint(-2, 2)
            arm_r = -18 + random.randint(-2, 2)
            self.mouth_open = 0.85
        elif self.state == "greeting" or self.state == "waving":
            arm_r = -int(math.sin(t * 5) * 15) - 15
        elif self.state == "thinking":
            arm_r = -20
            body_y = int(2 * (abs(t % 3 - 1.5) - 0.75))
        elif self.state == "speaking":
            self.mouth_open = abs((t * 4) % 2 - 1)
            body_y = int((abs(t % 1.5 - 0.75) - 0.375))
        elif self.state == "sleeping":
            body_y = 3
            arm_l = arm_r = 15
        elif self.state in ("happy", "celebrating", "victory"):
            body_y = -int(abs(math.sin(t * 3)) * 15)
            arm_l = -int(abs(math.sin(t * 2)) * 20)
            arm_r = -int(abs(math.sin(t * 2 + 1)) * 20)
        elif self.state == "listening":
            body_y = int(1.5 * (abs(t % 2 - 1) - 0.5))

        if self.state not in ("speaking", "powerup"):
            self.mouth_open = max(0, self.mouth_open - 0.05)

        self.draw(body_offset_y=body_y, leg_l=leg_l, leg_r=leg_r,
                   arm_l=arm_l, arm_r=arm_r, stride_x=stride_x, lift_l=lift_l, lift_r=lift_r)

        self.anim_job = root.after(33, lambda: self._animate(root))



class PetWindow:
    """
    Main desktop pet window.
    - Transparent, frameless, always-on-top tkinter window
    - Animated Minecraft-style character (canvas fallback)
    - Right-click context menu
    - Double-click opens chat panel
    - Draggable
    - Click-through when not hovering
    """

    def __init__(self, settings: dict):
        self.settings = settings
        self.win_x = settings.get("x", 100)
        self.win_y = settings.get("y", 100)
        self.win_w = settings.get("size", 280)
        self.win_h = int(self.win_w * 1.14)  # aspect ratio
        self.click_through_enabled = settings.get("click_through_enabled", True)
        self.always_on_top = settings.get("always_on_top", True)
        self.state = "idle"
        self.hwnd = None
        self.dragging = False
        self.drag_start_x = 0
        self.drag_start_y = 0

        # Sub-components (set after init)
        self.movement_controller = None
        self.mouse_tracker = None
        self.chat_panel_obj = None
        self.tray_icon = None

        # Callbacks
        self.on_exit_callback = None

        self._build_window()

    def _build_window(self):
        self.root = tk.Tk()
        self.root.title("CHASE")
        self.root.overrideredirect(True)        # Remove title bar
        self.root.attributes("-topmost", self.always_on_top)
        self.root.attributes("-transparentcolor", TRANSPARENT_COLOR)
        self.root.configure(bg=TRANSPARENT_COLOR)
        self.root.geometry(f"{self.win_w}x{self.win_h}+{self.win_x}+{self.win_y}")
        self.root.resizable(False, False)

        # Canvas
        self.canvas = tk.Canvas(
            self.root,
            width=self.win_w, height=self.win_h,
            bg=TRANSPARENT_COLOR,
            highlightthickness=0,
            bd=0,
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Character renderer
        self.character = CanvasPetCharacter(self.canvas, size=self.win_w)
        cfg = self.settings.get("character_config", {})
        self.character.apply_character_config(cfg)
        self.character.start_animation(self.root)

        # Settings Auto-Sync loop (syncs customization changes from React Character Studio)
        self.root.after(2000, self._schedule_settings_sync)

        # Bind events
        self.canvas.bind("<Button-1>", self._on_left_click)
        self.canvas.bind("<Double-Button-1>", self._on_double_click)
        self.canvas.bind("<Button-3>", self._on_right_click)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_drag_release)
        self.canvas.bind("<Enter>", lambda e: self.on_mouse_enter())
        self.canvas.bind("<Leave>", lambda e: self.on_mouse_leave())

        # Apply Windows transparency flags after window is mapped
        self.root.update_idletasks()
        self.root.after(200, self._apply_win32_flags)

        # Greeting on start
        self.root.after(500, lambda: self.set_character_state("greeting"))
        self.root.after(3000, lambda: self.set_character_state("idle"))

    def _apply_win32_flags(self):
        """Apply Win32 layered window flags for true transparency."""
        try:
            import ctypes
            hwnd = ctypes.windll.user32.FindWindowW(None, "CHASE")
            if hwnd:
                self.hwnd = hwnd
                _apply_window_flags(hwnd)
                print(f"[PetWindow] Applied Win32 flags to hwnd={hwnd}")
            else:
                # Try getting hwnd from winfo_id
                self.hwnd = self.root.winfo_id()
                _apply_window_flags(self.hwnd)
                print(f"[PetWindow] Applied Win32 flags via winfo_id={self.hwnd}")
        except Exception as e:
            print(f"[PetWindow] Win32 flags error: {e}")

    # ===== WINDOW MANAGEMENT =====

    def move_window(self, x: int, y: int):
        """Called by movement controller to reposition window."""
        self.win_x = x
        self.win_y = y
        self.root.after(0, lambda: self.root.geometry(
            f"{self.win_w}x{self.win_h}+{x}+{y}"
        ))

    def show(self):
        self.root.deiconify()
        self.root.attributes("-topmost", True)

    def hide(self):
        self.root.withdraw()

    # ===== MOUSE EVENTS =====

    def on_mouse_enter(self):
        """Mouse entered character area — disable click-through."""
        if self.click_through_enabled and self.hwnd:
            try:
                _remove_click_through(self.hwnd)
            except Exception:
                pass
        self.canvas.config(cursor="hand2")

    def on_mouse_leave(self):
        """Mouse left character area — re-enable click-through."""
        if self.click_through_enabled and self.hwnd:
            try:
                _enable_click_through(self.hwnd)
            except Exception:
                pass
        self.canvas.config(cursor="")

    def on_mouse_move(self, mx: int, my: int):
        """Mouse moved near character (from mouse_tracker thread)."""
        pass  # Head look handled by canvas character animation

    def _on_left_click(self, event):
        if self.movement_controller:
            self.movement_controller.wake_up()
        self._drag_start(event)

    def _on_double_click(self, event):
        """Double-click opens chat panel."""
        self._open_chat()

    def _on_right_click(self, event):
        """Show context menu."""
        self._show_context_menu(event.x_root, event.y_root)

    def _drag_start(self, event):
        self.dragging = True
        self.drag_start_x = event.x_root - self.win_x
        self.drag_start_y = event.y_root - self.win_y

    def _on_drag(self, event):
        if self.dragging:
            new_x = event.x_root - self.drag_start_x
            new_y = event.y_root - self.drag_start_y
            self.win_x = new_x
            self.win_y = new_y
            self.root.geometry(f"{self.win_w}x{self.win_h}+{new_x}+{new_y}")
            if self.movement_controller:
                self.movement_controller.x = new_x
                self.movement_controller.y = new_y
                self.movement_controller.target_x = new_x
                self.movement_controller.target_y = new_y

    def _on_drag_release(self, event):
        self.dragging = False
        # Save new position
        try:
            update_position(self.win_x, self.win_y)
        except Exception:
            pass

    # ===== CHARACTER STATE =====

    def set_facing(self, facing: int):
        """Update horizontal facing direction (1 = right, -1 = left, 0 = forward)."""
        self.root.after(0, lambda: setattr(self.character, 'facing', facing))

    def set_character_state(self, state: str):
        """Update the character animation state."""
        self.state = state
        self.character.set_state(state)
        if self.movement_controller:
            if state in ("walking", "running") and self.movement_controller.state != state:
                self.movement_controller.trigger_walk(run=(state == "running"))
            elif state in ("idle", "sitting", "sleeping", "thinking", "happy", "speaking"):
                if self.movement_controller.state in ("walking", "running"):
                    self.movement_controller.set_state(state)
                    self.character.facing = 0

    def on_movement_state_change(self, state: str):
        """Called by movement controller when state changes."""
        self.root.after(0, lambda: self.set_character_state(state))

    # ===== CONTEXT MENU =====

    def _show_context_menu(self, x: int, y: int):
        menu = tk.Menu(self.root, tearoff=0, bg="#161b22", fg="#c9d1d9",
                       activebackground="#238636", activeforeground="white",
                       relief=tk.FLAT, bd=0, font=("Segoe UI", 10))

        # Header
        menu.add_command(label="  CHASE AI  ", state=tk.DISABLED,
                         font=("Segoe UI Bold", 11))
        menu.add_separator()

        # Interaction
        menu.add_command(label="  🎤 Voice Command (Hey CHASE)", command=self._trigger_voice_command)
        menu.add_command(label="  Talk to CHASE", command=self._open_chat)
        menu.add_command(label="  Open Dashboard", command=self._open_dashboard)
        menu.add_separator()

        # Movement sub-menu
        move_menu = tk.Menu(menu, tearoff=0, bg="#161b22", fg="#c9d1d9",
                             activebackground="#238636", activeforeground="white",
                             relief=tk.FLAT, bd=0, font=("Segoe UI", 10))
        move_menu.add_command(label="Walk Around",
                               command=lambda: self.movement_controller and self.movement_controller.walk_around())
        move_menu.add_command(label="Follow Mouse",
                               command=lambda: self.movement_controller and self.movement_controller.follow_mouse())
        move_menu.add_command(label="Stay Here",
                               command=lambda: self.movement_controller and self.movement_controller.stay_here())
        move_menu.add_separator()
        move_menu.add_command(label="Speed: Slow",
                               command=lambda: self.movement_controller and self.movement_controller.set_speed(1.0))
        move_menu.add_command(label="Speed: Normal",
                               command=lambda: self.movement_controller and self.movement_controller.set_speed(2.0))
        move_menu.add_command(label="Speed: Fast",
                               command=lambda: self.movement_controller and self.movement_controller.set_speed(4.0))
        menu.add_cascade(label="  Movement", menu=move_menu)
        menu.add_separator()

        # Character actions
        menu.add_command(label="  Wave",
                          command=lambda: self.set_character_state("greeting"))
        menu.add_command(label="  Sleep / Wake",
                          command=self._toggle_sleep)
        menu.add_command(label="  Celebrate!",
                          command=lambda: self.set_character_state("celebrating"))
        menu.add_separator()

        # Settings
        menu.add_command(label="  Toggle Click-Through",
                          command=self._toggle_click_through)
        menu.add_command(label="  Toggle Always-On-Top",
                          command=self._toggle_always_on_top)
        menu.add_separator()

        # Size sub-menu
        size_menu = tk.Menu(menu, tearoff=0, bg="#161b22", fg="#c9d1d9",
                             activebackground="#238636", activeforeground="white",
                             relief=tk.FLAT, bd=0, font=("Segoe UI", 10))
        for label, sz in [("Small (200px)", 200), ("Medium (280px)", 280),
                           ("Large (350px)", 350), ("XL (420px)", 420)]:
            size_menu.add_command(label=label, command=lambda s=sz: self._resize(s))
        menu.add_cascade(label="  Character Size", menu=size_menu)
        menu.add_separator()

        menu.add_command(label="  Exit CHASE", command=self._on_exit)
        menu.tk_popup(x, y)

    # ===== ACTIONS =====

    def _trigger_voice_command(self):
        """Trigger immediate voice command recognition in the companion interface."""
        import webbrowser
        webbrowser.open("http://localhost:5173?voice=1")
        self.set_character_state("listening")
        self.root.after(4000, lambda: self.set_character_state("idle"))

    def _open_chat(self):
        if self.chat_panel_obj:
            self.chat_panel_obj.show(self.win_x, self.win_y, self.win_w, self.win_h)
        self.set_character_state("greeting")
        self.root.after(2500, lambda: self.set_character_state("idle"))

    def _open_dashboard(self):
        """Open the main CHASE dashboard in the default browser."""
        import webbrowser
        webbrowser.open("http://localhost:5173")

    def _toggle_sleep(self):
        if self.state == "sleeping":
            self.set_character_state("greeting")
            if self.movement_controller:
                self.movement_controller.wake_up()
            self.root.after(2500, lambda: self.set_character_state("idle"))
        else:
            self.set_character_state("sleeping")

    def _toggle_click_through(self):
        self.click_through_enabled = not self.click_through_enabled
        if self.hwnd:
            if self.click_through_enabled:
                _enable_click_through(self.hwnd)
            else:
                _remove_click_through(self.hwnd)

    def _toggle_always_on_top(self):
        self.always_on_top = not self.always_on_top
        self.root.attributes("-topmost", self.always_on_top)

    def _schedule_settings_sync(self):
        """Periodically checks pet_settings.json for live customization updates (fast 500ms sync)."""
        try:
            from settings_persistence import load as load_latest
            latest = load_latest()
            latest_cfg = latest.get("character_config", {})
            if latest_cfg:
                cfg_str = json.dumps(latest_cfg, sort_keys=True)
                if not hasattr(self, "_last_synced_cfg_str") or self._last_synced_cfg_str != cfg_str:
                    self._last_synced_cfg_str = cfg_str
                    self.settings = latest
                    self.character.apply_character_config(latest_cfg)
                    # Trigger an immediate redraw
                    self.character.draw()
        except Exception as e:
            pass
        self.root.after(500, self._schedule_settings_sync)

    def _resize(self, size: int):
        self.win_w = size
        self.win_h = int(size * 1.14)
        self.root.geometry(f"{self.win_w}x{self.win_h}+{self.win_x}+{self.win_y}")
        self.canvas.config(width=self.win_w, height=self.win_h)
        # Recreate character at new size
        if self.character.anim_job:
            self.canvas.after_cancel(self.character.anim_job)
        self.character = CanvasPetCharacter(self.canvas, size=self.win_w)
        cfg = self.settings.get("character_config", {})
        self.character.apply_character_config(cfg)
        self.character.set_state(self.state)
        self.character.start_animation(self.root)
        try:
            update_setting("size", size)
        except Exception:
            pass

    def _on_exit(self):
        """Clean shutdown."""
        # Save position
        try:
            update_position(self.win_x, self.win_y)
        except Exception:
            pass
        if self.movement_controller:
            self.movement_controller.stop()
        if self.mouse_tracker:
            self.mouse_tracker.stop()
        if self.chat_panel_obj:
            self.chat_panel_obj.destroy()
        self.character.stop_animation()
        try:
            self.root.destroy()
        except Exception:
            pass
        if self.on_exit_callback:
            try:
                self.on_exit_callback()
            except Exception:
                pass

    def run(self):
        """Start the tkinter main loop."""
        self.root.mainloop()

