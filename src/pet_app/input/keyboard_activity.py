"""Opt-in Raw Input: transient down/modifier filtering, only count/time leave here."""
import ctypes
from ctypes import wintypes
import sys
import threading
import time


class ActivityMailbox:
    def __init__(self):
        self._lock = threading.Lock()
        self._count, self._latest = 0, 0.

    def push(self, timestamp):
        with self._lock:
            self._count = min(4096, self._count + 1)
            self._latest = timestamp

    def drain(self):
        with self._lock:
            result = self._latest, self._count
            self._latest, self._count = 0., 0
            return result


class RawInputDevice(ctypes.Structure):
    _fields_ = [("usage_page", wintypes.USHORT), ("usage", wintypes.USHORT),
                ("flags", wintypes.DWORD), ("target", wintypes.HWND)]


class RawInputHeader(ctypes.Structure):
    _fields_ = [("kind", wintypes.DWORD), ("size", wintypes.DWORD),
                ("device", wintypes.HANDLE), ("parameter", wintypes.WPARAM)]


class RawKeyboard(ctypes.Structure):
    _fields_ = [("make_code", wintypes.USHORT), ("flags", wintypes.USHORT),
                ("reserved", wintypes.USHORT), ("virtual_key", wintypes.USHORT),
                ("message", wintypes.UINT), ("extra", wintypes.ULONG)]


class RawKeyboardPacket(ctypes.Structure):
    _fields_ = [("header", RawInputHeader), ("keyboard", RawKeyboard)]


MODIFIERS = frozenset((0x10, 0x11, 0x12, 0x5B, 0x5C,
                       0xA0, 0xA1, 0xA2, 0xA3, 0xA4, 0xA5))


class RawKeyboardActivity:
    def __init__(self):
        self.mailbox = ActivityMailbox()
        self.running = False
        self._hwnd = None
        self.error = None
        self._api = None

    def _load_api(self):
        if sys.platform != "win32":
            raise OSError("Keyboard Buddy requires Windows")
        if self._api is None:
            self._api = ctypes.WinDLL("user32", use_last_error=True)
            self._api.RegisterRawInputDevices.argtypes = [ctypes.POINTER(RawInputDevice), wintypes.UINT, wintypes.UINT]
            self._api.RegisterRawInputDevices.restype = wintypes.BOOL
            self._api.GetRawInputData.argtypes = [wintypes.HANDLE, wintypes.UINT, ctypes.c_void_p,
                                                ctypes.POINTER(wintypes.UINT), wintypes.UINT]
            self._api.GetRawInputData.restype = wintypes.UINT

    def start(self, hwnd):
        if self.running and self._hwnd == hwnd:
            return
        self.stop()
        self._load_api()
        # Generic Desktop / Keyboard, INPUTSINK only: no NOLEGACY/NOHOTKEYS.
        device = RawInputDevice(1, 6, 0x100, hwnd)
        if not self._api.RegisterRawInputDevices(ctypes.byref(device), 1, ctypes.sizeof(device)):
            raise OSError("raw_input_register_failed")
        self.mailbox.drain()
        self._hwnd, self.running, self.error = hwnd, True, None

    def stop(self):
        self.running = False
        self.mailbox.drain()
        if self._hwnd is not None:
            device = RawInputDevice(1, 6, 1, None)  # REMOVE requires NULL target.
            if not self._api.RegisterRawInputDevices(ctypes.byref(device), 1, ctypes.sizeof(device)):
                raise OSError("raw_input_remove_failed")
            self._hwnd = None

    def handle(self, message, raw_handle):
        if message != 0xFF or not self.running:
            return
        header = RawInputHeader()
        size = wintypes.UINT(ctypes.sizeof(header))
        copied = self._api.GetRawInputData(raw_handle, 0x10000005, ctypes.byref(header),
                                          ctypes.byref(size), ctypes.sizeof(header))
        if copied != ctypes.sizeof(header):
            self.error = "raw_input_header_failed"
            return
        if header.kind != 1:  # Only keyboard; never copy mouse/HID payloads.
            return
        # Keyboard data is 16 bytes; allow the 8-byte RAWINPUT union padding.
        if not ctypes.sizeof(RawKeyboardPacket) <= header.size <= ctypes.sizeof(RawKeyboardPacket) + 8:
            self.error = "raw_input_keyboard_size_failed"
            return
        buffer = ctypes.create_string_buffer(header.size)
        size = wintypes.UINT(header.size)
        try:
            copied = self._api.GetRawInputData(raw_handle, 0x10000003, buffer,
                                              ctypes.byref(size), ctypes.sizeof(header))
            if copied != header.size:
                self.error = "raw_input_keyboard_read_failed"
                return
            packet = RawKeyboardPacket.from_buffer(buffer)
            # BREAK is key-up. A held ordinary key may repeat; modifiers never
            # count, including generic and left/right Ctrl/Shift/Alt/Win.
            if (packet.header.kind == 1 and not packet.keyboard.flags & 1 and
                    0 < packet.keyboard.virtual_key < 0xFF and
                    packet.keyboard.virtual_key not in MODIFIERS):
                self.mailbox.push(time.monotonic())
        finally:
            # No key identities/state/history are retained or logged.
            ctypes.memset(buffer, 0, len(buffer))

    def drain(self):
        if self.error:
            raise OSError(self.error)
        return self.mailbox.drain()
