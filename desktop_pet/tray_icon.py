"""
CHASE Desktop Pet - System Tray Icon
Uses ctypes + Windows Shell_NotifyIcon API (no pystray needed).
Provides: Show/Hide, Talk to CHASE, Dashboard, Exit.
"""
import ctypes
import ctypes.wintypes
import threading
import struct
import sys
import os


# Windows Shell constants
NIF_MESSAGE  = 0x00000001
NIF_ICON     = 0x00000002
NIF_TIP      = 0x00000004
NIM_ADD      = 0x00000000
NIM_MODIFY   = 0x00000001
NIM_DELETE   = 0x00000002
WM_USER      = 0x0400
TRAY_MSG     = WM_USER + 20
WM_LBUTTONDBLCLK = 0x0203
WM_RBUTTONUP     = 0x0205

# Window class
CS_HREDRAW = 0x0002
CS_VREDRAW = 0x0001
WS_OVERLAPPED = 0x00000000
CW_USEDEFAULT = 0x80000000
WM_DESTROY = 0x0002
WM_COMMAND = 0x0111

IDM_SHOW    = 1001
IDM_HIDE    = 1002
IDM_TALK    = 1003
IDM_DASH    = 1004
IDM_EXIT    = 1005

WNDPROC = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.wintypes.HWND,
                               ctypes.c_uint, ctypes.wintypes.WPARAM,
                               ctypes.wintypes.LPARAM)


class WNDCLASS(ctypes.Structure):
    _fields_ = [
        ("style",         ctypes.wintypes.UINT),
        ("lpfnWndProc",   WNDPROC),
        ("cbClsExtra",    ctypes.c_int),
        ("cbWndExtra",    ctypes.c_int),
        ("hInstance",     ctypes.wintypes.HINSTANCE),
        ("hIcon",         ctypes.wintypes.HICON),
        ("hCursor",       ctypes.wintypes.HICON),
        ("hbrBackground", ctypes.wintypes.HBRUSH),
        ("lpszMenuName",  ctypes.wintypes.LPCWSTR),
        ("lpszClassName", ctypes.wintypes.LPCWSTR),
    ]


class NOTIFYICONDATA(ctypes.Structure):
    _fields_ = [
        ("cbSize",           ctypes.wintypes.DWORD),
        ("hWnd",             ctypes.wintypes.HWND),
        ("uID",              ctypes.c_uint),
        ("uFlags",           ctypes.c_uint),
        ("uCallbackMessage", ctypes.c_uint),
        ("hIcon",            ctypes.wintypes.HICON),
        ("szTip",            ctypes.c_wchar * 128),
    ]


class TrayIcon:
    """
    Minimal system tray icon using raw Win32 API.
    Runs its own message loop in a background thread.
    """
    def __init__(self, pet_window):
        self.pet = pet_window
        self.hwnd = None
        self.nid = None
        self.running = False
        self.thread = None

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True, name="TrayIcon")
        self.thread.start()

    def stop(self):
        self.running = False
        if self.hwnd:
            try:
                ctypes.windll.user32.PostMessageW(self.hwnd, 0x0012, 0, 0)  # WM_QUIT
            except Exception:
                pass

    def _run(self):
        try:
            self._create_window()
            self._add_tray_icon()
            self._message_loop()
        except Exception as e:
            print(f"[TrayIcon] Error: {e}")
        finally:
            self._remove_tray_icon()

    def _create_window(self):
        hinstance = ctypes.windll.kernel32.GetModuleHandleW(None)

        self._wndproc = WNDPROC(self._window_proc)

        wc = WNDCLASS()
        wc.lpfnWndProc = self._wndproc
        wc.hInstance = hinstance
        wc.lpszClassName = "CHASE_TrayClass"
        ctypes.windll.user32.RegisterClassW(ctypes.byref(wc))

        self.hwnd = ctypes.windll.user32.CreateWindowExW(
            0, "CHASE_TrayClass", "CHASE Tray",
            WS_OVERLAPPED, 0, 0, 0, 0,
            None, None, hinstance, None
        )

    def _window_proc(self, hwnd, msg, wparam, lparam):
        if msg == TRAY_MSG:
            if lparam == WM_RBUTTONUP:
                self._show_context_menu(hwnd)
            elif lparam == WM_LBUTTONDBLCLK:
                self._on_show()
        elif msg == WM_COMMAND:
            cmd = wparam & 0xFFFF
            if cmd == IDM_SHOW:
                self._on_show()
            elif cmd == IDM_HIDE:
                self._on_hide()
            elif cmd == IDM_TALK:
                self._on_talk()
            elif cmd == IDM_DASH:
                self._on_dashboard()
            elif cmd == IDM_EXIT:
                self._on_exit()
        elif msg == WM_DESTROY:
            ctypes.windll.user32.PostQuitMessage(0)
        return ctypes.windll.user32.DefWindowProcW(hwnd, msg, wparam, lparam)

    def _add_tray_icon(self):
        self.nid = NOTIFYICONDATA()
        self.nid.cbSize = ctypes.sizeof(NOTIFYICONDATA)
        self.nid.hWnd = self.hwnd
        self.nid.uID = 1
        self.nid.uFlags = NIF_MESSAGE | NIF_ICON | NIF_TIP
        self.nid.uCallbackMessage = TRAY_MSG
        # Use default app icon
        self.nid.hIcon = ctypes.windll.user32.LoadIconW(None, ctypes.wintypes.LPCWSTR(32512))
        self.nid.szTip = "CHASE AI Desktop Pet"
        ctypes.windll.shell32.Shell_NotifyIconW(NIM_ADD, ctypes.byref(self.nid))

    def _remove_tray_icon(self):
        if self.nid:
            ctypes.windll.shell32.Shell_NotifyIconW(NIM_DELETE, ctypes.byref(self.nid))

    def _show_context_menu(self, hwnd):
        hMenu = ctypes.windll.user32.CreatePopupMenu()
        # Add menu items
        MF_STRING = 0x00000000
        MF_SEPARATOR = 0x00000800
        ctypes.windll.user32.AppendMenuW(hMenu, MF_STRING, IDM_SHOW, "Show CHASE")
        ctypes.windll.user32.AppendMenuW(hMenu, MF_STRING, IDM_HIDE, "Hide CHASE")
        ctypes.windll.user32.AppendMenuW(hMenu, MF_SEPARATOR, 0, None)
        ctypes.windll.user32.AppendMenuW(hMenu, MF_STRING, IDM_TALK, "Talk to CHASE")
        ctypes.windll.user32.AppendMenuW(hMenu, MF_STRING, IDM_DASH, "Open Dashboard")
        ctypes.windll.user32.AppendMenuW(hMenu, MF_SEPARATOR, 0, None)
        ctypes.windll.user32.AppendMenuW(hMenu, MF_STRING, IDM_EXIT, "Exit CHASE")

        # Get cursor position
        pt = ctypes.wintypes.POINT()
        ctypes.windll.user32.GetCursorPos(ctypes.byref(pt))
        ctypes.windll.user32.SetForegroundWindow(hwnd)
        ctypes.windll.user32.TrackPopupMenu(
            hMenu, 0x0002,  # TPM_LEFTALIGN | TPM_RIGHTBUTTON
            pt.x, pt.y, 0, hwnd, None
        )
        ctypes.windll.user32.DestroyMenu(hMenu)

    def _message_loop(self):
        msg = ctypes.wintypes.MSG()
        while self.running:
            ret = ctypes.windll.user32.GetMessageW(ctypes.byref(msg), None, 0, 0)
            if ret <= 0:
                break
            ctypes.windll.user32.TranslateMessage(ctypes.byref(msg))
            ctypes.windll.user32.DispatchMessageW(ctypes.byref(msg))

    def _on_show(self):
        if self.pet and self.pet.root:
            self.pet.root.after(0, self.pet.show)

    def _on_hide(self):
        if self.pet and self.pet.root:
            self.pet.root.after(0, self.pet.hide)

    def _on_talk(self):
        if self.pet and self.pet.root:
            self.pet.root.after(0, self.pet._open_chat)

    def _on_dashboard(self):
        if self.pet and self.pet.root:
            self.pet.root.after(0, self.pet._open_dashboard)

    def _on_exit(self):
        if self.pet and self.pet.root:
            self.pet.root.after(0, self.pet._on_exit)

