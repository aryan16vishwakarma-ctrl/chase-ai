"""
CHASE Desktop Pet - Mouse Tracker
Polls mouse position to detect hover over character window,
toggle click-through, and send look-at data.
"""
import threading
import time
import ctypes
import ctypes.wintypes


class MouseTracker:
    def __init__(self, pet_window):
        self.pet = pet_window
        self.running = False
        self.thread = None
        self.last_x = 0
        self.last_y = 0
        self.hover = False
        self.poll_rate = 0.05  # 50ms = 20Hz

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._loop, daemon=True, name="MouseTracker")
        self.thread.start()

    def stop(self):
        self.running = False

    def get_cursor_pos(self):
        pt = ctypes.wintypes.POINT()
        ctypes.windll.user32.GetCursorPos(ctypes.byref(pt))
        return pt.x, pt.y

    def _is_over_pet(self, mx, my):
        try:
            wx = self.pet.win_x
            wy = self.pet.win_y
            ww = self.pet.win_w
            wh = self.pet.win_h
            # Shrink hit area to character body (center 60%)
            margin_x = int(ww * 0.2)
            margin_y = int(wh * 0.1)
            return (wx + margin_x <= mx <= wx + ww - margin_x and
                    wy + margin_y <= my <= wy + wh - margin_y)
        except Exception:
            return False

    def _loop(self):
        while self.running:
            try:
                mx, my = self.get_cursor_pos()
                if mx != self.last_x or my != self.last_y:
                    self.last_x, self.last_y = mx, my
                    over = self._is_over_pet(mx, my)
                    if over and not self.hover:
                        self.hover = True
                        self.pet.on_mouse_enter()
                    elif not over and self.hover:
                        self.hover = False
                        self.pet.on_mouse_leave()
                    if over:
                        self.pet.on_mouse_move(mx, my)
            except Exception as e:
                pass
            time.sleep(self.poll_rate)

