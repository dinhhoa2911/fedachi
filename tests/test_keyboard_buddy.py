import unittest

from pet_app.domain.keyboard_buddy import KeyboardBuddy
from pet_app.input.keyboard_activity import ActivityMailbox


class KeyboardBuddyTests(unittest.TestCase):
    def test_default_off_and_normalized_activity_lifecycle(self):
        buddy = KeyboardBuddy()
        self.assertFalse(buddy.enabled)
        self.assertIsNone(buddy.advance(.1, 4))
        buddy.set_enabled(True)
        self.assertEqual(buddy.advance(.1, 1), "typing_started")
        self.assertEqual(buddy.state, "keyboard_type")
        self.assertEqual(buddy.advance(.1, 5), "typing_active")
        self.assertGreater(buddy.elapsed, 0)
        buddy.advance(.19)
        self.assertEqual(buddy.state, "keyboard_type")
        self.assertEqual(buddy.advance(.02), "typing_stopped")
        self.assertEqual(buddy.state, "keyboard_idle")
        self.assertEqual(buddy.speed, 1.)

    def test_fast_repeated_activity_keeps_timeline_and_bounds_speed(self):
        buddy = KeyboardBuddy()
        buddy.set_enabled(True)
        buddy.advance(.03, 4096)
        for _ in range(100):
            buddy.advance(.03, 4096)
        self.assertGreater(buddy.elapsed, 4)
        self.assertEqual(buddy.speed, 1.5)
        buddy.reset()
        self.assertEqual((buddy.state, buddy.elapsed), ("keyboard_idle", 0))
        buddy.set_enabled(False)
        buddy.advance(100, 20)
        self.assertEqual(buddy.state, "keyboard_idle")

    def test_invalid_data_rejected(self):
        buddy = KeyboardBuddy()
        for delta, count in ((-1, 1), (float("nan"), 0), (True, 0), (.1, True), (.1, 4097), (.1, -1)):
            with self.subTest(delta=delta, count=count), self.assertRaises(ValueError):
                buddy.advance(delta, count)

    def test_mailbox_has_constant_storage_and_clears(self):
        box = ActivityMailbox()
        for i in range(10000):
            box.push(float(i))
        self.assertEqual(box.drain(), (9999., 4096))
        self.assertEqual(box.drain(), (0., 0))

    def test_native_callback_filters_modifiers_and_keyup_then_wipes_payload(self):
        import ctypes
        from types import SimpleNamespace
        from pet_app.input.keyboard_activity import (RawKeyboardActivity, RawInputHeader,
                                                    RawKeyboardPacket, MODIFIERS)
        source = RawKeyboardActivity()
        calls = []
        buffers = []
        key, flags = 0x41, 0
        def read(handle, command, data, size, header_size):
            calls.append(command)
            if command == 0x10000005:
                header = ctypes.cast(data, ctypes.POINTER(RawInputHeader)).contents
                header.kind, header.size = 1, ctypes.sizeof(RawKeyboardPacket)
                return ctypes.sizeof(RawInputHeader)
            self.assertEqual(command, 0x10000003)
            buffers.append(data)
            packet = RawKeyboardPacket.from_buffer(data)
            packet.header.kind = 1
            packet.keyboard.virtual_key, packet.keyboard.flags = key, flags
            return ctypes.sizeof(RawKeyboardPacket)
        source._api = SimpleNamespace(GetRawInputData=read)
        source.handle(0xFF, 123)
        self.assertEqual(calls, [])
        source.running = True
        source.handle(0xFF, 123)
        self.assertEqual(calls, [0x10000005, 0x10000003])
        self.assertEqual(source.drain()[1], 1)
        for key in MODIFIERS:
            for flags in (0, 1, 2, 3):
                source.handle(0xFF, 123)
        self.assertEqual(source.drain()[1], 0)
        key, flags = 0x41, 1
        source.handle(0xFF, 123)
        self.assertEqual(source.drain()[1], 0)
        key, flags = 0x41, 0
        for _ in range(5):
            source.handle(0xFF, 123)
        self.assertEqual(source.drain()[1], 5)
        # A modifier hold after real typing must not refresh the idle deadline.
        buddy = KeyboardBuddy()
        buddy.set_enabled(True)
        buddy.advance(.01, 1)
        key, flags = 0x11, 0
        for _ in range(11):
            source.handle(0xFF, 123)
            buddy.advance(.02, source.drain()[1])
        self.assertEqual(buddy.state, "keyboard_idle")
        self.assertTrue(all(bytes(buffer) == bytes(len(buffer)) for buffer in buffers))

    def test_source_rejects_oversize_payload_before_copying(self):
        import ctypes
        from types import SimpleNamespace
        from pet_app.input.keyboard_activity import RawKeyboardActivity, RawInputHeader
        source = RawKeyboardActivity()
        calls = []
        def read(handle, command, data, size, header_size):
            calls.append(command)
            header = ctypes.cast(data, ctypes.POINTER(RawInputHeader)).contents
            header.kind, header.size = 1, 1000000
            return ctypes.sizeof(RawInputHeader)
        source._api = SimpleNamespace(GetRawInputData=read)
        source.running = True
        source.handle(0xFF, 123)
        self.assertEqual(calls, [0x10000005])
        with self.assertRaises(OSError):
            source.drain()
