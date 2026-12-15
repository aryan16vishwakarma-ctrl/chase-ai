"""
CHASE Desktop Pet - Movement Controller
State machine for authentic Minecraft-style desktop movement.
Keeps the companion grounded on the taskbar/bottom shelf and walks
horizontally with stride-synchronized pacing instead of random diagonal flying.
"""
import threading
import time
import random
import ctypes
import ctypes.wintypes


class MovementState:
    IDLE = "idle"
    WALKING = "walking"
    RUNNING = "running"
    LOOKING = "looking"
    SLEEPING = "sleeping"
    GREETING = "greeting"
    LISTENING = "listening"
    TALKING = "talking"
    FOLLOWING = "following"
    STAYING = "staying"


def get_screen_size():
    user32 = ctypes.windll.user32
    return user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)


def get_work_area():
    """Returns usable desktop area (excludes taskbar)."""
    rect = ctypes.wintypes.RECT()
    ctypes.windll.user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0)
    return rect.left, rect.top, rect.right, rect.bottom


class MovementController:
    def __init__(self, pet_window):
        self.pet = pet_window
        self.state = MovementState.IDLE
        self.running = False
        self.thread = None

        # Screen bounds
        sl, st, sr, sb = get_work_area()
        self.screen_left = sl
        self.screen_top = st
        self.screen_right = sr
        self.screen_bottom = sb

        self.char_w = pet_window.settings.get("size", 280)
        self.char_h = int(self.char_w * 1.14)

        # Ground level on desktop (resting on top of Windows taskbar)
        self.ground_y = self.screen_bottom - self.char_h - 4
        self.x = pet_window.settings.get("x", self.screen_right - self.char_w - 60)
        self.y = pet_window.settings.get("y", self.ground_y)

        # Automatically ground to taskbar if placed or loaded near bottom
        if self.y > self.screen_bottom - self.char_h - 120 or self.y < self.screen_top:
            self.y = self.ground_y

        self.target_x = self.x
        self.target_y = self.y
        self.facing = 0  # 1 = facing right, -1 = facing left, 0 = frontal

        # Config
        self.speed = 2.4  # px per tick (~70-80 px/s natural Minecraft walking speed)
        self.movement_enabled = pet_window.settings.get("movement_enabled", True)
        self.movement_interval = pet_window.settings.get("movement_interval", 18)

        # Timers
        self.idle_timer = 0
        self.state_timer = 0
        self.sleep_threshold = 120  # seconds before sleeping

        self.tick_rate = 0.033  # ~30 fps loop

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._loop, daemon=True, name="MovementController")
        self.thread.start()

    def stop(self):
        self.running = False

    def set_state(self, state: str):
        self.state = state
        self.state_timer = 0
        self.pet.on_movement_state_change(state)

    def pick_next_walk(self):
        """Pick a natural horizontal walking stroll along the desktop ground."""
        margin = 60
        min_x = self.screen_left + margin
        max_x = self.screen_right - self.char_w - margin

        # Decide direction based on screen edges
        if self.x < min_x + 140:
            direction = 1  # near left edge, walk right
        elif self.x > max_x - 140:
            direction = -1  # near right edge, walk left
        else:
            direction = 1 if random.random() < 0.5 else -1

        # Natural Minecraft stroll distance between 180px and 380px
        distance = random.randint(180, 380)
        self.target_x = max(min_x, min(max_x, self.x + direction * distance))
        self.target_y = self.y  # Always stay horizontal, NO diagonal floating!

        self.facing = 1 if self.target_x > self.x else -1
        self.pet.set_facing(self.facing)
        self.set_state(MovementState.WALKING)

    def trigger_walk(self, run: bool = False):
        """Externally triggered walk or run (e.g. from Dashboard or Voice command)."""
        self.movement_enabled = True
        margin = 60
        min_x = self.screen_left + margin
        max_x = self.screen_right - self.char_w - margin

        direction = 1 if (self.x < (min_x + max_x) // 2) else -1
        distance = random.randint(240, 440)
        self.target_x = max(min_x, min(max_x, self.x + direction * distance))
        self.target_y = self.y

        self.facing = 1 if self.target_x > self.x else -1
        self.pet.set_facing(self.facing)
        self.set_state(MovementState.RUNNING if run else MovementState.WALKING)

    def clamp_position(self):
        self.x = max(self.screen_left, min(self.x, self.screen_right - self.char_w))
        self.y = max(self.screen_top, min(self.y, self.screen_bottom - self.char_h))

    def _move_toward_target(self):
        dx = self.target_x - self.x
        dist = abs(dx)

        if dist < 4:
            self.x = self.target_x
            self.clamp_position()
            self.pet.move_window(int(self.x), int(self.y))
            return True  # arrived

        is_running = self.state in (MovementState.RUNNING, "running")
        step_mult = 2.4 if is_running else 1.4
        step = min(self.speed * step_mult, dist)

        self.x += step if dx > 0 else -step
        self.clamp_position()
        self.pet.move_window(int(self.x), int(self.y))
        return False

    def _loop(self):
        while self.running:
            try:
                self._tick()
            except Exception as e:
                print(f"[Movement] Tick error: {e}")
            time.sleep(self.tick_rate)

    def _tick(self):
        self.state_timer += self.tick_rate
        self.idle_timer += self.tick_rate

        if not self.movement_enabled:
            return

        if self.state == MovementState.IDLE:
            # Decide to walk horizontally after idle interval
            if self.state_timer > self.movement_interval + random.uniform(-4, 6):
                self.pick_next_walk()
            # Sleep if idle too long
            elif self.idle_timer > self.sleep_threshold:
                self.set_state(MovementState.SLEEPING)

        elif self.state in (MovementState.WALKING, MovementState.RUNNING, "walking", "running"):
            arrived = self._move_toward_target()
            if arrived:
                self.facing = 0
                self.pet.set_facing(0)
                # Stand idle, look around
                if random.random() < 0.4:
                    self.set_state(MovementState.LOOKING)
                else:
                    self.set_state(MovementState.IDLE)
                self.idle_timer = 0
                self.state_timer = 0

        elif self.state == MovementState.LOOKING:
            if self.state_timer > 3 + random.uniform(0, 3):
                self.set_state(MovementState.IDLE)

        elif self.state == MovementState.SLEEPING:
            if self.idle_timer < 1:  # reset externally
                self.set_state(MovementState.GREETING)

        elif self.state == MovementState.GREETING:
            if self.state_timer > 2.5:
                self.set_state(MovementState.IDLE)

        elif self.state in (MovementState.TALKING, MovementState.LISTENING):
            pass

        elif self.state == MovementState.FOLLOWING:
            try:
                pt = ctypes.wintypes.POINT()
                ctypes.windll.user32.GetCursorPos(ctypes.byref(pt))
                target_x = pt.x - self.char_w // 2
                self.target_x = target_x
                self.target_y = self.y
                self.facing = 1 if self.target_x > self.x else -1
                self.pet.set_facing(self.facing)
                self._move_toward_target()
            except Exception:
                pass

        elif self.state == MovementState.STAYING:
            pass

    def wake_up(self):
        self.idle_timer = 0
        if self.state == MovementState.SLEEPING:
            self.set_state(MovementState.GREETING)

    def follow_mouse(self):
        self.set_state(MovementState.FOLLOWING)
        self.movement_enabled = True

    def walk_around(self):
        self.movement_enabled = True
        self.pick_next_walk()

    def stay_here(self):
        self.set_state(MovementState.STAYING)

    def go_to_favourite(self, fav_x, fav_y):
        self.target_x = fav_x
        self.target_y = self.ground_y
        self.facing = 1 if self.target_x > self.x else -1
        self.pet.set_facing(self.facing)
        self.set_state(MovementState.WALKING)
        self.movement_enabled = True

    def set_speed(self, speed: float):
        self.speed = max(0.8, min(6.0, speed))

    def get_position(self):
        return int(self.x), int(self.y)
